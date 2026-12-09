# Flowtable bridge/VLAN metadata

Compilation exposed two invalid insertion positions in the context-rebased
708 bridge teardown patch. Rebased its fields explicitly onto the current
u16 flow tuple bitfield (16 bits total) and route.out bitfield alongside
needs_gso_segment. No metadata is placed in the flow hash key or outside
its containing structure. Earlier context-only success was not semantic
validation; further compile and network tests remain required.
