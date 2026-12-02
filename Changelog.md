BrcmPatchRAM Changelog
======================
#### v2.7.3
- Added `-btlfxa2dpcheck` Fast-Connect A2DP patch for "connected but no sound" on third-party controllers
- Added `-btlfxadvsets` BLE advertising sets / extended scanning patches for third-party controllers
- Limited `-btlfxadvsets` to macOS 26.4.x, the only build its patterns were made for (`-btlfxadvsetsforce` overrides)
- Fixed `-btlfxadvsets` capability patch leaving the upper bits of the returned value undefined
- Added `btlfx-patched` property listing how often and at how many places every patch was applied
- Log each patch once per place instead of on every page re-read
- Limited `-btlfxadvsets` further to build 25E253, checked when `bluetoothd` loads (`kern.osversion` is still empty when the patcher starts)
- `-btlfxa2dpcheck` and `-btlfxadvsets` edits are skipped in a page where their pattern matches twice
- Patches are only applied to pages that validated cleanly
- `-btlfxboardid` only uses a well-formed `Mac-…` board-id
- Added `scripts/check_advsets.py` to check the advsets patterns against a `bluetoothd` binary
- Fixed `-btlfxa2dpcheck` also patching the "Unable to get firmware image file buffer" error path on 15.7 (24H232): the pattern now includes the gate's log type and matches the "Failed to read BT clock" gate only
- Limited `-btlfxa2dpcheck` to verified builds (24H232), checked against `kern.osversion` when `bluetoothd` loads (`-btlfxa2dpcheckforce` overrides)
- `-btlfxa2dpcheck` and `-btlfxadvsets` keep the first place they patched and leave any other match alone, across pages (`ambiguous` in `btlfx-patched`)
- Patch and refusal messages are logged from a thread call instead of the page-in path
- `scripts/check_advsets.py --patches a2dp` / `a2dp-legacy` checks the a2dpcheck gate

#### v2.7.2
- Added `bluetoothd` patches for macOS 26 (thx @spotlightishere et al)

#### v2.7.1
- Added constants for macOS 26 support

#### v2.7.0
- Improved performance on macOS 15+ by disabling incompatible patches
- Require setting bluetoothExternalDongleFailed and bluetoothInternalControllerInfo NVRAM variables on all macOS versions
- Added `-btlfxnvramcheck` to work without NVRAM variables on older systems
- Disabled automatic `board-id` patch in bluetoothd on macOS 14+, since it is unused by Intel BT
- Added `-btlfxboardid` boot argument to patch `board-id` on on macOS 14+ if absolutely necessary.

#### v2.6.9
- Added constants for macOS 15 support

#### v2.6.8
- Added vendor callback patch for Bluetooth power status toggling on macOS 13.3+ (thx @zxystd)
- Added patch that skips Internal Bluetooth Controller NVRAM checking (thx @zxystd)

#### v2.6.7
- Added constants for macOS 14 support

#### v2.6.6
- Added firmware for legacy BCM20702A1 (thx @chapuza)

#### v2.6.5
- Fixed legacy Mac compatibility (thx @AsdMonio)

#### v2.6.4
- Improve compatibility with BCM43142A0 on macOS Big Sur (thx lalithkota)

#### v2.6.3
- Added constants for macOS 13 support
- Fixed Skip Address Check patch for 13.0 Beta 1 and newer

#### v2.6.2
- Added Skip Address Check patch for 12.4 Beta 3 and newer (thx @khronokernel)

#### v2.6.1
- Improved BlueToolFixup compatibility with macOS 12b10 (thx @dhinakg, @williambj1)
- Fixed bluetooth support on MBP15,4 and other similar boards (thx @dhinakg, @usr-sse2)
- Fixed bluetooth not working on macOS 12 after the first power cycle (thx @williambj1, @zxystd)

#### v2.6.0
- Added BlueToolFixup for macOS 12 compatibility

#### v2.5.9
- Added BCM94352Z identifiers for injection

#### v2.5.8
- Added BCM94360Z3 identifiers for injection

#### v2.5.7
- Added BCM94360Z4 identifiers for injection

#### v2.5.6
- Added inject Laird BT851 Bluetooth 5.0 USB dongle
- Added legacy Bluetooth injection kext

#### v2.5.5
- Initial MacKernelSDK and Xcode 12 compatibility
- Added bundled BrcmPatchRAM.kext to the binaries

#### v2.5.4
- Added inject BCM2070 - BCM943224HMB, BCM943225HMB Combo

#### v2.5.3
- Fix parsing firmware versions (e.g. 8785 is 4689)
- Use 4689 firmware for DW1820A [0a5c:6412]
- Log uncompressed firmware SHA-1 in DEBUG builds
- Reworked device reset to improve compatibility (thx @mishurov)

#### v2.5.2
- Revert DW1820A from 8785 to 8784 [0a5c:6412]
- Add older firmwares from 12.0.1.1012
- Add `bpr_handshake` boot argument to override handshake support mode
- Change `bpr_preresetdelay=0` behaviour to no longer imply `bpr_handshake=1`

#### v2.5.1
- Add Lenovo 00JT494 [0a5c:6414]

#### v2.5.0
- Initial import based on @headkaze [2.2.12](https://github.com/headkaze/OS-X-BrcmPatchRAM/releases)
- Merged BrcmPatchRAM3 improvements authored by @Mieze
