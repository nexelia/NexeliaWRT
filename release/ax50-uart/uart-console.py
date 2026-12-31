#!/usr/bin/env python3
"""AX50 serial console: no automatic boot, environment changes or flash commands."""
import argparse
import sys
import serial
from serial.tools import list_ports, miniterm

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--list',action='store_true',help='List ports without opening them')
    p.add_argument('--port',help='/dev/ttyUSB0 or COM3')
    p.add_argument('--baud',type=int,default=115200)
    a=p.parse_args()
    if a.list:
        for port in list_ports.comports():print(port.device,port.description)
        return 0
    if not a.port:p.error('Choose --port or --list')
    if a.baud<=0:p.error('Invalid baud rate')
    connection=serial.serial_for_url(a.port,baudrate=a.baud,bytesize=8,parity='N',stopbits=1,
        timeout=0.2,rtscts=False,dsrdtr=False,xonxoff=False,do_not_open=True)
    connection.dtr=False;connection.rts=False
    try:
        connection.open()
        terminal=miniterm.Miniterm(connection,echo=False,eol='lf')
        terminal.exit_character=chr(29)
        print('UART console; no automatic commands. Exit Ctrl+].',file=sys.stderr)
        terminal.start();terminal.join(True);terminal.stop();terminal.join()
    finally:connection.close()
    return 0

if __name__=='__main__':raise SystemExit(main())
