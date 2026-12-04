# NexeliaWRT: official-main rebase experiment

Base: official OpenWrt main. Hardware and working feature delta imported from
NexeliaWRT Beta1, based on Mateusz Przybylski's AX50 port and upstream/vendor
work. Original source headers/authorship are retained. This is not a clean-room
replacement for that hardware work. See MAINLINE-IMPORT.json for pinned inputs.

Kernel baseline: 6.18 LTS, the version selected by official main for Lantiq.
Donor 6.12 hardware patches have been staged under patches-6.18 for validation;
this relocation is NOT evidence that they apply or that the drivers compile.
Pending common-file changes are retained separately for manual porting.

This branch has not booted on AX50. Do not flash an image from this experiment.
Beta1 remains the running/validated reference and is maintained separately.
Device-tree bank selection, image layout, recovery and a full regression test
of client/AP, Ethernet, USB, telemetry, NAT/relayd and offload remain required.
