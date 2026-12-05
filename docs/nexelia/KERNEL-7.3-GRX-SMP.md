# GRX500 SMP/GIC migration

Rebased the existing Beta1 GRX500 CPS safeguards and firmware VMB handoff
onto Linux7.3 cluster_boot_config. Core-power state now belongs to each
cluster. Old patch058's CPU3 handoff was folded into057, retaining the
CPU2-online prerequisite and refusal to reset firmware-owned secondary
cores. The primary-core fallback remains when the VMB is unavailable.
GIC interrupt latch clearing and local-cluster firmware IRQ preservation
retain the original hardware-specific behavior. Other clusters use the
current upstream initialization path.

This is a source migration. Compilation and hardware validation pending;
no boot or stability claim is made by this document.
