#!/usr/bin/env python3
"""Nexelia AX50 first-install GUI for Windows and Debian."""
from dataclasses import dataclass
from pathlib import Path
import contextlib
import hashlib
import io
import json
import os
import re
import stat
import uuid
import sys
import urllib.request

from PyQt6.QtCore import QObject, QThread, pyqtSignal, pyqtSlot, QTimer
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QApplication, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPushButton, QPlainTextEdit, QProgressBar,
    QVBoxLayout, QGridLayout, QWidget,
)

import engine
import portable

portable.install(engine)
HERE = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parent))
CATALOG = json.loads((HERE / 'catalog.json').read_text(encoding='utf-8'))
FIRMWARE = CATALOG['images']
cache_base = os.environ.get('LOCALAPPDATA') or os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache'
IMAGE_CACHE = Path(cache_base) / 'nexelia-ax50' / 'images'


@dataclass(frozen=True)
class VerifiedImage:
    path: Path
    data: bytes
    sha256: str
    kernel_len: int
    rootfs_len: int
    title: str


def prepare_image_cache():
    for directory in (IMAGE_CACHE.parent, IMAGE_CACHE):
        directory.mkdir(parents=True, mode=0o700, exist_ok=True)
        info = os.lstat(directory)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise ValueError(f"Niedozwolony katalog obrazów: {directory}")
        if os.name != 'nt':
            descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                opened = os.fstat(descriptor)
                if opened.st_uid != os.geteuid() or not os.path.samestat(info, opened):
                    raise ValueError(f"Katalog obrazów ma nieprawidłowego właściciela: {directory}")
                # Safely migrate this application's legacy cache permissions.
                os.fchmod(descriptor, 0o700)
            finally:
                os.close(descriptor)


def read_image_snapshot(path, require_owner=False):
    flags = os.O_RDONLY | getattr(os, 'O_BINARY', 0) | getattr(os, 'O_NOFOLLOW', 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise ValueError(f"Nie można bezpiecznie otworzyć obrazu: {path}") from exc
    try:
        opened = os.fstat(descriptor)
        linked = os.lstat(path)
        if (not stat.S_ISREG(opened.st_mode) or stat.S_ISLNK(linked.st_mode)
                or not stat.S_ISREG(linked.st_mode) or not os.path.samestat(opened, linked)):
            raise ValueError(f"Obraz nie jest niezmienionym zwykłym plikiem: {path}")
        if require_owner and os.name != 'nt' and opened.st_uid != os.geteuid():
            raise ValueError(f"Obraz ma nieprawidłowego właściciela: {path}")
        source = os.fdopen(descriptor, 'rb')
        descriptor = -1
        with source:
            if opened.st_size > 64 * 1024 * 1024:
                raise ValueError('Obraz przekracza dozwolony rozmiar')
            data = source.read(64 * 1024 * 1024 + 1)
            if len(data) > 64 * 1024 * 1024:
                raise ValueError('Obraz przekracza dozwolony rozmiar')
            return data
    finally:
        if descriptor >= 0:
            os.close(descriptor)


def download_image(item, temp):
    errors = []
    for url in [item['url'], *item.get('fallback_urls', [])]:
        # Public downloads never need credentials, including CI's GitHub token.
        request = urllib.request.Request(url, headers={
            'Accept': 'application/octet-stream', 'User-Agent': 'Nexelia-AX50-Installer'})
        digest = hashlib.sha256()
        try:
            with urllib.request.urlopen(request, timeout=30) as source, temp.open('xb') as output:
                while chunk := source.read(1024 * 1024):
                    output.write(chunk)
                    digest.update(chunk)
                    if output.tell() > 64 * 1024 * 1024:
                        raise ValueError('Obraz przekracza dozwolony rozmiar')
            if digest.hexdigest() != item['sha256']:
                raise ValueError('Pobrany obraz ma niezgodną sumę SHA-256')
            return
        except Exception as exc:
            temp.unlink(missing_ok=True)
            errors.append(type(exc).__name__)
    raise RuntimeError('Nie udało się pobrać obrazu z serwera ani kopii zapasowej: ' + ', '.join(errors))


def verify_image(item):
    path = HERE / 'images' / item['filename']
    if not path.is_file():
        path = IMAGE_CACHE / item['filename']
        if not path.is_file():
            prepare_image_cache()
            temp = path.with_name('.' + uuid.uuid4().hex + '.download')
            try:
                download_image(item, temp)
                temp.replace(path)
            finally:
                temp.unlink(missing_ok=True)
        else:
            prepare_image_cache()
    data = read_image_snapshot(path, require_owner=path.parent == IMAGE_CACHE)
    actual = hashlib.sha256(data).hexdigest()
    if actual != item['sha256']:
        raise ValueError(f"Niezgodna suma SHA-256: {item['filename']}")
    with contextlib.redirect_stdout(io.StringIO()):
        fs, kernel, _, title = engine.unpack_and_verify_fullimage_bytes(data, str(path))
    return VerifiedImage(path, data, actual, len(kernel), len(fs), title)


class LogSink(io.TextIOBase):
    def __init__(self, emit):
        self.emit, self.pending = emit, ''

    def write(self, data):
        self.pending += data
        while '\n' in self.pending:
            line, self.pending = self.pending.split('\n', 1)
            if line:
                self.emit(re.sub(r'stok=[^\s)]+', 'stok=[ukryty]', line))
        return len(data)

    def flush(self):
        if self.pending:
            self.emit(self.pending)
            self.pending = ''


class InstallWorker(QObject):
    line = pyqtSignal(str)
    done = pyqtSignal(bool, str)

    def __init__(self, ip, image, key_path):
        super().__init__()
        self.ip, self.image, self.key_path = ip, image, key_path

    @pyqtSlot()
    def run(self):
        sink = LogSink(self.line.emit)
        try:
            args = [self.ip, str(self.image.path), '--slot', 'auto']
            if self.key_path:
                args += ['--identity', self.key_path]
            with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
                code = engine.main(
                    args,
                    firmware_data=self.image.data,
                    expected_sha256=self.image.sha256,
                )
            sink.flush()
            self.done.emit(code == 0, 'Zapis zakończony. Sprawdź rzeczywisty rozruch routera.')
        except SystemExit as exc:
            sink.flush()
            self.done.emit(False, str(exc))
        except Exception as exc:
            sink.flush()
            self.done.emit(False, f'{type(exc).__name__}: {exc}')


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('NexeliaWRT · pierwsza instalacja AX50')
        self.setWindowIcon(QIcon(str(HERE / 'nexelia-wrt.png')))
        self.resize(920, 820)
        self.setStyleSheet('''
            QMainWindow, QWidget { background: #091325; color: #eef6ff; font-size: 15px; }
            QLabel#brand { font-size: 26px; font-weight: 750; }
            QLabel#subtle { color: #a6bad2; }
            QLabel#title { font-size: 27px; font-weight: 750; }
            QLabel#notice { color: #ffda93; background: #271f1a; border: 1px solid #6f5636;
                            border-radius: 12px; padding: 12px; }
            QPushButton#card { text-align: left; min-height: 80px; padding: 12px;
                               border: 1px solid #415976; border-radius: 14px; background: #0b192e;
                               font-size: 17px; font-weight: 650; }
            QPushButton#card:checked { background: #103638; border: 2px solid #56e3ca; }
            QPushButton#action { background: #103638; border: 1px solid #56e3ca;
                                 border-radius: 9px; padding: 9px; font-weight: 650; }
            QPushButton#action:disabled { background: #17243a; color: #7e91a8; border-color: #415976; }
            QLineEdit, QPlainTextEdit { background: #0b192e; border: 1px solid #415976;
                                       border-radius: 8px; padding: 6px; color: #eef6ff; }
            QLineEdit:focus, QPlainTextEdit:focus { border-color: #56e3ca; }
            QProgressBar { border: 1px solid #415976; border-radius: 6px; background: #0b192e;
                           text-align: center; }
            QProgressBar::chunk { background: #56e3ca; }
        ''')
        self.thread = None
        self.risk_notice_shown = False
        self.worker = None
        self.image = None
        center = QWidget()
        self.setCentralWidget(center)
        layout = QVBoxLayout(center)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(14)
        brand = QLabel('Nexelia<span style="color:#56e3ca">WRT</span>')
        brand.setObjectName('brand')
        layout.addWidget(brand)
        subtitle = QLabel('TP-Link Archer AX50 v1 EU · pierwsza instalacja przez sieć')
        subtitle.setObjectName('subtle')
        layout.addWidget(subtitle)
        title = QLabel('Pierwsza instalacja')
        title.setObjectName('title')
        layout.addWidget(title)
        layout.addWidget(QLabel('Wybierz system, który ma uruchamiać się po włączeniu routera.'))
        cards = QGridLayout()
        self.selected_index = 0
        self.cards = []
        for index, item in enumerate(FIRMWARE):
            card = QPushButton(item['title'] + '\n' + item['platform'] + '\n' + item['status'])
            card.setObjectName('card')
            card.setCheckable(True)
            card.setChecked(index == 0)
            card.clicked.connect(lambda _checked, n=index: self.select_system(n))
            cards.addWidget(card, index // 2, index % 2)
            self.cards.append(card)
        layout.addLayout(cards)
        self.notice = QLabel()
        self.notice.setWordWrap(True)
        self.notice.setObjectName('notice')
        layout.addWidget(self.notice)
        form = QFormLayout()
        self.ip = QLineEdit('192.168.0.1')
        form.addRow('Adres routera', self.ip)
        key_row = QHBoxLayout()
        self.key = QLineEdit()
        self.key.setPlaceholderText('Klucz SSH dla wcześniej autoryzowanego dostępu root')
        key_row.addWidget(self.key)
        browse = QPushButton('Wybierz…')
        browse.clicked.connect(self.choose_key)
        key_row.addWidget(browse)
        form.addRow('Klucz SSH', key_row)
        layout.addLayout(form)
        row = QHBoxLayout()
        self.check = QPushButton('Sprawdź obraz')
        self.check.setObjectName('action')
        self.check.clicked.connect(self.check_image)
        row.addWidget(self.check)
        self.install = QPushButton('Wgraj do nieaktywnego banku')
        self.install.setObjectName('action')
        self.install.setEnabled(False)
        self.install.clicked.connect(self.start_install)
        row.addWidget(self.install)
        layout.addLayout(row)
        self.progress = QProgressBar()
        self.progress.setRange(0, 5)
        layout.addWidget(self.progress)
        self.status = QLabel('Wybierz obraz i sprawdź jego sumę.')
        self.status.setObjectName('subtle')
        layout.addWidget(self.status)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)
        footer = QLabel('Po pierwszej instalacji kolejne aktualizacje wykonasz w panelu routera.')
        footer.setObjectName('subtle')
        layout.addWidget(footer)
        self.log.appendPlainText('Wybierz system i sprawdź obraz. Brak połączenia z routerem do naciśnięcia „Wgraj”.')
        self.select_system(0)

    def showEvent(self, event):
        super().showEvent(event)
        if not self.risk_notice_shown:
            self.risk_notice_shown = True
            QTimer.singleShot(0, self.show_risk_notice)

    def show_risk_notice(self):
        text = (
            'Instalacja alternatywnego firmware na TP-Link Archer AX50 v1 EU '
            'może zakończyć się utratą ustawień, przerwą w dostępie do sieci '
            'lub uszkodzeniem urządzenia wymagającym naprawy przez UART.\n\n'
            'Przed instalacją wykonaj kopię ustawień i zapewnij stabilne zasilanie. '
            'Instalujesz na własne ryzyko. Twórcy NexeliaWRT nie ponoszą '
            'odpowiedzialności za szkody wynikłe z użycia instalatora i obrazów.'
        )
        box = QMessageBox(self)
        box.setWindowTitle('Ważne przed instalacją')
        box.setText(text)
        box.setIcon(QMessageBox.Icon.Warning)
        continue_button = box.addButton('Rozumiem ryzyko', QMessageBox.ButtonRole.AcceptRole)
        box.addButton('Zamknij program', QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() != continue_button:
            self.close()

    def select_system(self, index):
        self.selected_index = index
        for n, card in enumerate(self.cards):
            card.setChecked(n == index)
        self.invalidate()
        self.notice.setText(FIRMWARE[index]['description'])

    def choose_key(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Wybierz klucz prywatny SSH')
        if path:
            self.key.setText(path)

    def invalidate(self):
        self.image = None
        self.install.setEnabled(False)
        self.progress.setValue(0)

    def check_image(self):
        try:
            image = verify_image(FIRMWARE[self.selected_index])
        except (SystemExit, Exception) as exc:
            QMessageBox.critical(self, 'Błąd', str(exc))
            self.invalidate()
            return False
        self.image = image
        self.install.setEnabled(self.thread is None)
        self.log.appendPlainText(
            f"Obraz OK: {image.path.name}\n{image.title}; kernel {image.kernel_len} B, "
            f"rootfs {image.rootfs_len} B; SHA-256 {image.sha256}"
        )
        self.status.setText('Obraz sprawdzony. Instalacja wymaga połączenia z routerem.')
        return True

    def start_install(self):
        if not self.image or self.thread is not None:
            return
        ip, key = self.ip.text().strip(), self.key.text().strip()
        if not ip or not key:
            QMessageBox.critical(
                self,
                'Brak danych',
                'Podaj adres i klucz prywatny dla wcześniej autoryzowanego dostępu SSH root. '
                'Niezmodyfikowany firmware TP-Link nie jest obsługiwany.',
            )
            return
        warning = ('OWC to obraz eksperymentalny. Zachowana konfiguracja routera może '
                   'zmienić DHCP, adres LAN i przypisanie portów. Sprawdź sieć po restarcie.\n\n') \
                  if FIRMWARE[self.selected_index]['id'].startswith('owc') else ''
        text = (warning + 'Program zapisze nieaktywny bank AX50 i przełączy rozruch. '
                'Podczas operacji nie odłączaj zasilania. Kontynuować?')
        if QMessageBox.question(self, 'Potwierdzenie zapisu', text) != QMessageBox.StandardButton.Yes:
            return
        self.check.setEnabled(False)
        self.install.setEnabled(False)
        self.thread = QThread(self)
        self.worker = InstallWorker(ip, self.image, key)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.line.connect(self.on_line)
        self.worker.done.connect(self.on_done)
        self.worker.done.connect(self.thread.quit)
        self.thread.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self.thread_done)
        self.status.setText('Instalacja trwa…')
        self.thread.start()

    def on_line(self, line):
        self.log.appendPlainText(line)
        for stage in range(1, 6):
            if line.startswith(f'[{stage}/5]'):
                self.progress.setValue(stage)
                break

    def on_done(self, ok, message):
        self.status.setText(message if ok else 'Błąd instalacji: ' + message)
        self.log.appendPlainText(self.status.text())
        if not ok:
            QMessageBox.critical(self, 'Instalacja nie została potwierdzona', message)

    def thread_done(self):
        self.thread = None
        self.worker = None
        self.check.setEnabled(True)
        self.install.setEnabled(self.image is not None)

    def closeEvent(self, event):
        if self.thread is not None:
            QMessageBox.warning(self, 'Instalacja trwa', 'Poczekaj na zakończenie zapisu i restartu routera.')
            event.ignore()
        else:
            event.accept()


def self_test(include_ui=False):
    assert CATALOG['device'] == 'TP-Link Archer AX50 v1 EU'
    assert len(FIRMWARE) == 4
    assert {(item['target'], item['flavour']) for item in FIRMWARE} == {
        (target, flavour) for target in ('intel-mips', 'lantiq')
        for flavour in ('nexeliawrt', 'owc')}
    for item in FIRMWARE:
        image = verify_image(item)
        print(
            f"PASS {item['id']} {len(image.data)} B "
            f"kernel={image.kernel_len} rootfs={image.rootfs_len}"
        )
    for removed_name in ('patch_tplink_backup_bin', '_telnet_bootstrap_ssh', 'unlock_stock_ssh_via_webui'):
        assert not hasattr(engine, removed_name)
    if include_ui:
        app = QApplication.instance() or QApplication(sys.argv)
        window = Window()
        for index in range(len(FIRMWARE)):
            window.select_system(index)
            assert window.check_image()
        window.close()
    return 0

if __name__ == '__main__':
    if '--self-test' in sys.argv:
        sys.exit(self_test('--smoke-ui' in sys.argv))
    app = QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec())
