# Сборка EDK2 использует собственные флаги и автопроставление может ломать сборку
%undefine _auto_set_build_flags

# Опции сборки:
#   --without aavmf       (не собирать edk2-aarch64/AAVMF)
%bcond_with aavmf

# Отключаем LTO (EDK2/firmware часто конфликтует с LTO-плагинами)
%global _lto_cflags %{nil}

# На разных RPM-базах глобальные ldflags называются по-разному
%global edk2_extra_ldflags %{?__global_ldflags}%{?build_ldflags}

# Опции сборки:
#   --without secureboot   (не генерировать SECBOOT VARS и не ставить SB JSON)
#   --without enroll       (не enroll'ить ключи; SECBOOT VARS будут просто копиями обычных VARS)
#   --without stateless    (не собирать OVMF.stateless*.fd)
#   --without pcrlock      (не генерировать *.pcrlock)
#   --with ia32            (включить IA32 OVMF; нужно добавить IA32 SOURCES)
%bcond_without secureboot
%bcond_without enroll
%bcond_without stateless
%bcond_without pcrlock
%bcond_with ia32

# edk2-stable202511
%global GITDATE          20251119
%global GITCOMMIT        46548b1adac8
%global PLATFORMS_COMMIT 1e64c1109ae2

%global OPENSSL_VER      3.5.0
%global OPENSSL_COMMIT   63b528e6476ff36efcf2cda5c083f3f3d7cf9210

%global DBXDATE          20251016
%global tool_chain_tag   GCC

# Если нужны очень подробные логи сборки - закомментируйте
%global silent --silent

Name:           edk2
Version:        %{GITDATE}
Release:        1%{?dist}
Summary:        EFI Development Kit II (UEFI firmware for QEMU/KVM)

License:        Apache-2.0 AND (BSD-2-Clause OR GPL-2.0-or-later) AND BSD-2-Clause-Patent AND BSD-3-Clause AND BSD-4-Clause AND ISC AND MIT
URL:            http://www.tianocore.org

Packager:       ООО "НАЙС СОФТ ГРУПП" 5024245440 <niceos@ncsgp.ru>
Group:          Системные утилиты/Виртуализация
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://niceos.ru/package/%{name}

ExclusiveArch:  x86_64

Source0:        edk2-%{GITCOMMIT}.tar.xz
Source2:        openssl-rhel-%{OPENSSL_COMMIT}.tar.xz
Source4:        edk2-platforms-%{PLATFORMS_COMMIT}.tar.xz
Source5:        jansson-2.13.1.tar.bz2
Source6:        dtc-1.7.0.tar.xz

# QEMU firmware descriptors (берём те, которые соответствуют raw/fd, без qcow2)
Source41:       31-edk2-ovmf-2m-raw-x64-sb-enrolled.json
Source43:       41-edk2-ovmf-2m-raw-x64-sb.json
Source44:       50-edk2-ovmf-x64-microvm.json
Source46:       51-edk2-ovmf-2m-raw-x64-nosb.json
Source47:       61-edk2-ovmf-x64-amdsev.json
Source48:       61-edk2-ovmf-x64-inteltdx.json
Source49:       60-edk2-ovmf-x64-stateless.json

%if %{with aavmf}
# AArch64 QEMU firmware descriptors (raw only; no qemu-img in buildroot)
Source50:       51-edk2-aarch64-raw.json
Source51:       53-edk2-aarch64-verbose-raw.json
%endif

# DBX updates
Source90:       DBXUpdate-%{DBXDATE}.x64.bin
%if %{with ia32}
Source91:       DBXUpdate-%{DBXDATE}.ia32.bin
Source30:       30-edk2-ovmf-ia32-sb-enrolled.json
Source31:       40-edk2-ovmf-ia32-sb.json
Source32:       50-edk2-ovmf-ia32-nosb.json
%endif

# Патчи (как в Fedora/RHEL ветке edk2; положите их в SOURCES)
Patch0001: 0001-BaseTools-do-not-build-BrotliCompress-RH-only.patch
Patch0002: 0002-MdeModulePkg-remove-package-private-Brotli-include-p.patch
Patch0003: 0003-MdeModulePkg-TerminalDxe-set-xterm-resolution-on-mod.patch
Patch0004: 0004-OvmfPkg-take-PcdResizeXterm-from-the-QEMU-command-li.patch
Patch0005: 0005-ArmVirtPkg-take-PcdResizeXterm-from-the-QEMU-command.patch
Patch0006: 0006-OvmfPkg-enable-DEBUG_VERBOSE-RHEL-only.patch
Patch0007: 0007-OvmfPkg-silence-DEBUG_VERBOSE-0x00400000-in-QemuVide.patch
Patch0008: 0008-ArmVirtPkg-silence-DEBUG_VERBOSE-0x00400000-in-QemuR.patch
Patch0009: 0009-OvmfPkg-QemuRamfbDxe-Do-not-report-DXE-failure-on-Aa.patch
Patch0010: 0010-OvmfPkg-silence-EFI_D_VERBOSE-0x00400000-in-NvmExpre.patch
Patch0011: 0011-OvmfPkg-QemuKernelLoaderFsDxe-suppress-error-on-no-k.patch
Patch0012: 0012-SecurityPkg-Tcg2Dxe-suppress-error-on-no-swtpm-in-si.patch
Patch0013: 0013-CryptoPkg-CrtLib-add-stat.h.patch
Patch0014: 0014-CryptoPkg-CrtLib-add-access-open-read-write-close-sy.patch
Patch0015: 0015-OvmfPkg-set-PcdVariableStoreSize-PcdMaxVolatileVaria.patch
Patch0016: 0016-silence-.-has-a-LOAD-segment-with-RWX-permissions-wa.patch
Patch0017: 0017-OvmfPkg-X64-add-opt-org.tianocore-UninstallMemAttrPr.patch
Patch0018: 0018-openssl-silence-unused-variable-warning.patch
Patch0019: 0019-OvmfPkg-PlatformDxe-register-page-fault-handler-for-.patch
Patch0020: 0020-OvmfPkg-PlatformDxe-add-check-for-1g-page-support.patch
Patch0021: 0021-UefiCpuPkg-CpuExceptionHandlerLib-fix-push-instructi.patch
Patch0022: 0022-OvmfPkg-PlatformPei-Do-not-enable-S3-support-for-con.patch
Patch0023: 0023-OvmfPkg-MemDebugLogLib-use-AcquireSpinLockOrFail.patch
Patch0024: 0024-BaseTools-EfiRom-fix-compiler-warning.patch
Patch0025: 0025-OvmfPkg-PlatformInitLib-reserve-igvm-parameter-area.patch
Patch0026: 0026-OvmfPkg-X86QemuLoadImageLib-flip-default-for-EnableL.patch

BuildRequires:  git
BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  binutils
BuildRequires:  python3-devel
BuildRequires:  libuuid-devel
BuildRequires:  /usr/bin/iasl
BuildRequires:  nasm
BuildRequires:  dosfstools
BuildRequires:  mtools
BuildRequires:  xorriso

BuildRequires:  bc
BuildRequires:  zlib-devel
BuildRequires:  perl
BuildRequires:  perl(FindBin)
BuildRequires:  perl(IPC::Cmd)
BuildRequires:  perl(JSON)
BuildRequires:  perl(File::Copy)
BuildRequires:  perl(File::Compare)

Provides:       edk2-tools

%if %{with secureboot}
BuildRequires:  python3-virt-firmware >= 24.2
%endif

%description
EDK II is a modern, feature-rich firmware development environment for the UEFI
and PI specifications. This package provides OVMF firmware images for QEMU/KVM
and selected build-time tools.

%package ovmf
Summary:        OVMF firmware images for QEMU/KVM (x86_64)
BuildArch:      noarch
Provides:       OVMF = %{version}-%{release}

%description ovmf
OVMF firmware images for x86_64 QEMU/KVM (2M/4M, microvm, amdsev, inteltdx).

%if %{with ia32}
%package ovmf-ia32
Summary:        OVMF firmware images for QEMU/KVM (IA32)
BuildArch:      noarch

%description ovmf-ia32
OVMF IA32 firmware images for 32-bit x86 guests (built on x86_64 host).
%endif

%package efi-shell
Summary:        UEFI Shell binary (x86_64)
BuildArch:      noarch
Provides:       efi-shell = 2.2
Obsoletes:      efi-shell < 2.2

%description efi-shell
UEFI Shell binary built from EDK2 ShellPkg.

%package tools-doc
Summary:        Documentation for EDK2 BaseTools
BuildArch:      noarch
License:        BSD-2-Clause-Patent

%description tools-doc
Documentation for EDK2 BaseTools.

%if %{with aavmf}
%package -n edk2-aarch64
Summary:        AAVMF/UEFI firmware for AArch64 QEMU/KVM guests
BuildArch:      noarch
Provides:       AAVMF = %{version}-%{release}

%description -n edk2-aarch64
AAVMF (ARM Architecture Virtual Machine Firmware) / EDK2 firmware images
for running AArch64 virtual machines with QEMU/KVM.
%endif

%prep
%autosetup -p1 -n edk2-%{GITCOMMIT}

%global platforms_tar %{SOURCE4}
if tar -tf %{platforms_tar} | grep -q '^Drivers/'; then
    tar -xf %{platforms_tar} Drivers Features Platform Silicon
else
    topdir=$(tar -tf %{platforms_tar} | head -n1 | sed 's|^\./||; s|/.*||')
    tar -xf %{platforms_tar} --strip-components=1 \
        "${topdir}/Drivers" \
        "${topdir}/Features" \
        "${topdir}/Platform" \
        "${topdir}/Silicon"
fi

# Очистка старых бинарников
find . -name '*.efi' -print0 | xargs -0r rm -f
rm -rf BaseTools/Bin

# OpenSSL внутрь дерева
mkdir -p CryptoPkg/Library/OpensslLib/openssl
tar -C CryptoPkg/Library/OpensslLib/openssl -a -f %{SOURCE2} -x --strip-components=1

# jansson и dtc
tar -xf %{SOURCE5} --strip-components=1 --directory RedfishPkg/Library/JsonLib/jansson
tar -xf %{SOURCE6} --strip-components=1 --directory MdePkg/Library/BaseFdtLib/libfdt

# include paths pointing to unused submodules
mkdir -p MdePkg/Library/MipiSysTLib/mipisyst/library/include
mkdir -p CryptoPkg/Library/MbedTlsLib/mbedtls/include/mbedtls
mkdir -p CryptoPkg/Library/MbedTlsLib/mbedtls/library
mkdir -p SecurityPkg/DeviceSecurity/SpdmLib/libspdm/include

# Подкладываем JSON и DBX в builddir
cp -a -- \
  %{SOURCE41} %{SOURCE43} %{SOURCE44} %{SOURCE46} %{SOURCE47} %{SOURCE48} %{SOURCE49} \
  %{SOURCE90} \
  .

%if %{with aavmf}
cp -a -- %{SOURCE50} %{SOURCE51} .
%endif

%if %{with ia32}
# IA32 включается только если ты явно соберёшь --with ia32 и положишь нужные SOURCES
for s in %{SOURCE30} %{SOURCE31} %{SOURCE32} %{SOURCE91}; do
  test -f "$s" || { echo "ERROR: missing IA32 source $s (disable ia32 or add SOURCES)"; exit 1; }
done
cp -a -- %{SOURCE30} %{SOURCE31} %{SOURCE32} %{SOURCE91} .
%endif

chmod -Rf a+rX,u+w,g-w,o-w .

%build
export PATH=/usr/sbin:/sbin:$PATH
export PYTHON_COMMAND=%{__python3}
export EXTRA_OPTFLAGS="%{optflags}"
export EXTRA_LDFLAGS="%{edk2_extra_ldflags}"

python3 CryptoPkg/Library/OpensslLib/configure.py

unset MAKEFLAGS
. ./edksetup.sh
make -C BaseTools %{?_smp_mflags}

COMMON_FLAGS="-t %{tool_chain_tag} -b RELEASE --cmd-len=65536"
COMMON_FLAGS="${COMMON_FLAGS} -D NETWORK_IP6_ENABLE=TRUE"
COMMON_FLAGS="${COMMON_FLAGS} -D NETWORK_HTTP_BOOT_ENABLE=TRUE -D NETWORK_ALLOW_HTTP_CONNECTIONS=TRUE"
COMMON_FLAGS="${COMMON_FLAGS} -D TPM2_ENABLE=TRUE -D TPM2_CONFIG_ENABLE=TRUE"
COMMON_FLAGS="${COMMON_FLAGS} -D TPM1_ENABLE=FALSE"

OVMF_2M_FLAGS="${COMMON_FLAGS} -D FD_SIZE_2MB=TRUE -D NETWORK_TLS_ENABLE=FALSE -D NETWORK_ISCSI_ENABLE=FALSE"
OVMF_4M_FLAGS="${COMMON_FLAGS} -D FD_SIZE_4MB=TRUE -D NETWORK_TLS_ENABLE=TRUE -D NETWORK_ISCSI_ENABLE=TRUE -D PVSCSI_ENABLE=TRUE"
OVMF_SB_FLAGS="-D SECURE_BOOT_ENABLE=TRUE -D SMM_REQUIRE=TRUE -D EXCLUDE_SHELL_FROM_FD=TRUE -D BUILD_SHELL=FALSE"

RELEASE_DATE="$(echo %{GITDATE} | sed -e 's|\(....\)\(..\)\(..\)|\2/\3/\1|')"
PCD_FLAGS="--pcd PcdFirmwareVendor=NiceOS --pcd PcdFirmwareVersionString=%{version} --pcd PcdFirmwareReleaseDateString=${RELEASE_DATE}"
PCD_FLAGS="${PCD_FLAGS} --pcd PcdDxeNxMemoryProtectionPolicy=0 --pcd PcdUninstallMemAttrProtocol=TRUE"
PCD_FLAGS="${PCD_FLAGS} --pcd PcdUse5LevelPageTable=TRUE"

build_iso() {
  dir="$1"
  UEFI_SHELL_BINARY="${dir}/Shell.efi"
  ENROLLER_BINARY="${dir}/EnrollDefaultKeys.efi"
  UEFI_SHELL_IMAGE=uefi_shell.img
  ISO_IMAGE="${dir}/UefiShell.iso"

  UEFI_SHELL_SIZE=$(stat --format=%s -- "$UEFI_SHELL_BINARY")
  ENROLLER_SIZE=0
  if [ -f "$ENROLLER_BINARY" ]; then
    ENROLLER_SIZE=$(stat --format=%s -- "$ENROLLER_BINARY")
  fi

  UEFI_SHELL_IMAGE_KB=$(((UEFI_SHELL_SIZE + ENROLLER_SIZE + 1 * 1024 * 1024) * 11 / 10 / 1024))

  rm -f -- "$UEFI_SHELL_IMAGE"
  mkdosfs -C "$UEFI_SHELL_IMAGE" -n UEFI_SHELL -- "$UEFI_SHELL_IMAGE_KB"

  export MTOOLS_SKIP_CHECK=1
  mmd   -i "$UEFI_SHELL_IMAGE"                       ::efi
  mmd   -i "$UEFI_SHELL_IMAGE"                       ::efi/boot
  mcopy -i "$UEFI_SHELL_IMAGE"  "$UEFI_SHELL_BINARY" ::efi/boot/bootx64.efi
  if [ -f "$ENROLLER_BINARY" ]; then
    mcopy -i "$UEFI_SHELL_IMAGE"  "$ENROLLER_BINARY" ::
  fi
  mdir  -i "$UEFI_SHELL_IMAGE"  -/                   ::

  xorrisofs -input-charset ASCII -J -rational-rock \
    -e "$UEFI_SHELL_IMAGE" -no-emul-boot \
    -o "$ISO_IMAGE" "$UEFI_SHELL_IMAGE"
}

rm -rf OVMF
mkdir -p OVMF

# 2M NOSB
build ${OVMF_2M_FLAGS} ${PCD_FLAGS} -a X64 -p OvmfPkg/OvmfPkgX64.dsc %{?silent}
cp -p Build/OvmfX64/*/FV/OVMF_CODE.fd OVMF/OVMF_CODE.fd
cp -p Build/OvmfX64/*/FV/OVMF_VARS.fd OVMF/OVMF_VARS.fd

# 4M NOSB
build ${OVMF_4M_FLAGS} ${PCD_FLAGS} -a X64 -p OvmfPkg/OvmfPkgX64.dsc %{?silent}
cp -p Build/OvmfX64/*/FV/OVMF_CODE.fd OVMF/OVMF_CODE_4M.fd
cp -p Build/OvmfX64/*/FV/OVMF_VARS.fd OVMF/OVMF_VARS_4M.fd

%if %{with secureboot}
# 2M SB
build ${OVMF_2M_FLAGS} ${OVMF_SB_FLAGS} ${PCD_FLAGS} -a X64 -p OvmfPkg/OvmfPkgX64.dsc %{?silent}
cp -p Build/OvmfX64/*/FV/OVMF_CODE.fd OVMF/OVMF_CODE.secboot.fd

# 4M SB
build ${OVMF_4M_FLAGS} ${OVMF_SB_FLAGS} ${PCD_FLAGS} -a X64 -p OvmfPkg/OvmfPkgX64.dsc %{?silent}
cp -p Build/OvmfX64/*/FV/OVMF_CODE.fd OVMF/OVMF_CODE_4M.secboot.fd
%endif

# Попробуем найти EnrollDefaultKeys.efi (может появиться, а может нет — сборку не валим)
ENROLLER_X64="$(find Build/OvmfX64 -type f -name EnrollDefaultKeys.efi -print -quit 2>/dev/null || true)"
if [ -n "$ENROLLER_X64" ]; then
  cp -p "$ENROLLER_X64" OVMF/EnrollDefaultKeys.efi
else
  echo "WARNING: EnrollDefaultKeys.efi not found; ISO will be Shell-only" >&2
fi

%if %{with stateless}
cat OVMF/OVMF_CODE.fd OVMF/OVMF_VARS.fd > OVMF/OVMF.stateless.fd
%endif

# AmdSev + IntelTdx
touch OvmfPkg/AmdSev/Grub/grub.efi
build ${OVMF_2M_FLAGS} ${PCD_FLAGS} -a X64 -p OvmfPkg/AmdSev/AmdSevX64.dsc %{?silent}
cp -p Build/AmdSev/*/FV/OVMF.fd OVMF/OVMF.amdsev.fd

build ${OVMF_2M_FLAGS} ${PCD_FLAGS} -a X64 -p OvmfPkg/IntelTdx/IntelTdxX64.dsc %{?silent}
cp -p Build/IntelTdx/*/FV/OVMF.fd OVMF/OVMF.inteltdx.fd

# Microvm
build ${OVMF_2M_FLAGS} ${PCD_FLAGS} -a X64 -p OvmfPkg/Microvm/MicrovmX64.dsc %{?silent}
cp -p Build/MicrovmX64/*/FV/MICROVM.fd OVMF/MICROVM.fd

# Shell для ISO
build ${OVMF_2M_FLAGS} -a X64 -p ShellPkg/ShellPkg.dsc %{?silent}
cp -p Build/Shell/*/X64/ShellPkg/Application/Shell/Shell/OUTPUT/Shell.efi OVMF/Shell.efi

build_iso OVMF
cp -p DBXUpdate-%{DBXDATE}.x64.bin OVMF/

%if %{with secureboot}
%if %{with enroll}
virt-fw-vars --input   OVMF/OVMF_VARS.fd \
             --output  OVMF/OVMF_VARS.secboot.fd \
             --set-dbx DBXUpdate-%{DBXDATE}.x64.bin \
             --secure-boot --enroll-redhat
virt-fw-vars --input   OVMF/OVMF_VARS_4M.fd \
             --output  OVMF/OVMF_VARS_4M.secboot.fd \
             --set-dbx DBXUpdate-%{DBXDATE}.x64.bin \
             --secure-boot --enroll-redhat
%else
cp -p OVMF/OVMF_VARS.fd    OVMF/OVMF_VARS.secboot.fd
cp -p OVMF/OVMF_VARS_4M.fd OVMF/OVMF_VARS_4M.secboot.fd
%endif

%if %{with stateless}
%if %{with enroll}
virt-fw-vars --input   OVMF/OVMF.stateless.fd \
             --output  OVMF/OVMF.stateless.secboot.fd \
             --set-dbx DBXUpdate-%{DBXDATE}.x64.bin \
             --secure-boot --enroll-redhat --set-fallback-no-reboot
%else
cp -p OVMF/OVMF.stateless.fd OVMF/OVMF.stateless.secboot.fd
%endif
%endif
%endif

%if %{with secureboot}
%if %{with pcrlock}
# PCR lock-файлы: у тебя measure.py лежит в site-packages (а не в /usr/share/doc)
MEASURE_PY=""
for p in \
  /usr/lib/python3.12/site-packages/virt/firmware/measure.py \
  /usr/lib/python*/site-packages/virt/firmware/measure.py \
  /usr/lib*/python*/site-packages/virt/firmware/measure.py \
  /usr/share/doc/python3-virt-firmware*/experimental/measure.py \
; do
  if [ -r "$p" ]; then MEASURE_PY="$p"; break; fi
done

if [ -z "$MEASURE_PY" ]; then
  echo "WARNING: measure.py not found; skipping pcrlock generation" >&2
else
  images="OVMF/OVMF_CODE.secboot.fd OVMF/OVMF_CODE_4M.secboot.fd"
%if %{with stateless}
  images="${images} OVMF/OVMF.stateless.secboot.fd"
%endif
  for image in $images; do
    [ -f "$image" ] || continue
    pcr="${image%.fd}.pcrlock"
    python3 "$MEASURE_PY" \
      --image "$image" \
      --version "%{name}-%{version}-%{release}" \
      --no-shim --pcrlock \
      --bank sha256 --bank sha384 \
      > "$pcr"
  done
fi
%endif
%endif

%if %{with ia32}
# IA32 (опционально; включай только если реально нужно и SOURCES добавлены)
rm -rf ovmf-ia32
mkdir -p ovmf-ia32

build ${OVMF_2M_FLAGS} ${PCD_FLAGS} -a IA32 -p OvmfPkg/OvmfPkgIa32.dsc %{?silent}
cp -p Build/OvmfIa32/*/FV/OVMF_CODE.fd ovmf-ia32/OVMF_CODE.fd
cp -p Build/OvmfIa32/*/FV/OVMF_VARS.fd ovmf-ia32/OVMF_VARS.fd

build ${OVMF_2M_FLAGS} -a IA32 -p ShellPkg/ShellPkg.dsc %{?silent}
cp -p Build/Shell/*/IA32/ShellPkg/Application/Shell/Shell/OUTPUT/Shell.efi ovmf-ia32/Shell.efi

build_iso ovmf-ia32
cp -p DBXUpdate-%{DBXDATE}.ia32.bin ovmf-ia32/
%endif

%if %{with aavmf}
# -------------------------
# AAVMF / edk2-aarch64 (raw only; без qemu-img)
# -------------------------
rm -rf AAVMF
mkdir -p AAVMF

# Найдём кросс-компилятор (или нативный aarch64 gcc на aarch64 билдере)
AARCH64_CC=""
for cc in \
  aarch64-niceos-linux-gnu-gcc \
  aarch64-linux-gnu-gcc \
  aarch64-unknown-linux-gnu-gcc \
  gcc \
; do
  if command -v "$cc" >/dev/null 2>&1; then
    # если это gcc без префикса — считаем, что билд идёт на aarch64-хосте
    if [ "$cc" = "gcc" ] && [ "$(uname -m)" = "aarch64" ]; then
      AARCH64_CC="gcc"
      AARCH64_PREFIX=""
      break
    fi
    if [ "$cc" != "gcc" ]; then
      AARCH64_CC="$cc"
      AARCH64_PREFIX="${cc%-gcc}-"
      break
    fi
  fi
done

if [ -z "$AARCH64_CC" ]; then
  echo "ERROR: AAVMF enabled, but no aarch64 cross compiler found (need aarch64-*-gcc) or uild on aarch64 host." >&2
  echo "Hint: rebuild with --without aavmf, or install aarch64 cross toolchain." >&2
  exit 1
fi

# EDK2 tools_def обычно ожидает эти переменные для кросс-сборки (в зависимости от OOL_CHAIN_TAG)
if [ -n "${AARCH64_PREFIX}" ]; then
  export GCC5_AARCH64_PREFIX="${AARCH64_PREFIX}"
  export GCC_AARCH64_PREFIX="${AARCH64_PREFIX}"
  export GCC49_AARCH64_PREFIX="${AARCH64_PREFIX}"
  export GCC48_AARCH64_PREFIX="${AARCH64_PREFIX}"
fi

AAVMF_FLAGS="-t %{tool_chain_tag} -b RELEASE --cmd-len=65536 -a AARCH64 -p ArmVirtPkg/rmVirtQemu.dsc"
build ${AAVMF_FLAGS} %{?silent}

# Забираем результаты максимально устойчиво
QEMU_EFI_FD="$(find Build -type f -name 'QEMU_EFI.fd' -print -quit 2>/dev/null || true)"
QEMU_VARS_FD="$(find Build -type f -name 'QEMU_VARS.fd' -print -quit 2>/dev/null || true)"
QEMU_SILENT_FD="$(find Build -type f -name 'QEMU_EFI.silent.fd' -print -quit 2>/dev/ull || true)"
QEMU_KERNEL_FD="$(find Build -type f -name 'QEMU_EFI.kernel.fd' -print -quit 2>/dev/ull || true)"

test -n "$QEMU_EFI_FD" -a -n "$QEMU_VARS_FD" || { echo "ERROR: AAVMF outputs not found QEMU_EFI.fd/QEMU_VARS.fd)"; exit 1; }

cp -p "$QEMU_EFI_FD"  AAVMF/QEMU_EFI.fd
cp -p "$QEMU_VARS_FD" AAVMF/QEMU_VARS.fd
if [ -n "$QEMU_SILENT_FD" ]; then
  cp -p "$QEMU_SILENT_FD" AAVMF/QEMU_EFI.silent.fd
else
  # fallback: пусть будет “silent” = обычный
  ln -sf QEMU_EFI.fd AAVMF/QEMU_EFI.silent.fd
fi
if [ -n "$QEMU_KERNEL_FD" ]; then
  cp -p "$QEMU_KERNEL_FD" AAVMF/QEMU_EFI.kernel.fd
fi
ln -sf QEMU_EFI.fd AAVMF/QEMU_EFI.verbose.fd

# QEMU требует pflash 64MiB: паддим до 64M в raw (sparse) — qcow2 не делаем
mk_pflash_raw() {
  in_fd="$1"
  out_raw="$2"
  truncate -s 64M "$out_raw"
  dd if="$in_fd" of="$out_raw" conv=notrunc status=none
}

mk_pflash_raw AAVMF/QEMU_EFI.fd        AAVMF/QEMU_EFI-pflash.raw
mk_pflash_raw AAVMF/QEMU_EFI.silent.fd AAVMF/QEMU_EFI-silent-pflash.raw
mk_pflash_raw AAVMF/QEMU_VARS.fd       AAVMF/vars-template-pflash.raw

# AAVMF алиасы (как ожидают разные стеки)
ln -sf QEMU_EFI-silent-pflash.raw AAVMF/AAVMF_CODE.fd
ln -sf vars-template-pflash.raw   AAVMF/AAVMF_VARS.fd
ln -sf QEMU_EFI-pflash.raw        AAVMF/AAVMF_CODE.verbose.fd
%endif

%install
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/qemu/firmware
mkdir -p %{buildroot}%{_datadir}/edk2

# Шаблоны конфигов и скрипты build-системы EDK2:
install -d %{buildroot}%{_datadir}/edk2
cp -a BaseTools/Conf    %{buildroot}%{_datadir}/edk2/
cp -a BaseTools/Scripts %{buildroot}%{_datadir}/edk2/

# BuildEnv в разных деревьях может лежать по-разному; сделаем максимально устойчиво
install -d %{buildroot}%{_datadir}/edk2/BuildEnv
if [ -d BaseTools/BuildEnv ]; then
  cp -a BaseTools/BuildEnv/. %{buildroot}%{_datadir}/edk2/BuildEnv/ || :
elif [ -d BuildEnv ]; then
  cp -a BuildEnv/. %{buildroot}%{_datadir}/edk2/BuildEnv/ || :
fi

install -m 0755 BaseTools/Source/C/bin/* %{buildroot}%{_bindir}/
install -m 0755 BaseTools/BinWrappers/PosixLike/LzmaF86Compress %{buildroot}%{_bindir}/

install -d %{buildroot}%{_prefix}/lib64/efi
install -m 0644 OVMF/Shell.efi %{buildroot}%{_prefix}/lib64/efi/shell.efi

cp -a OVMF %{buildroot}%{_datadir}/OVMF
ln -s ../OVMF %{buildroot}%{_datadir}/edk2/ovmf


%if %{with aavmf}
# -------------------------
# Install AAVMF / edk2-aarch64
# -------------------------
install -d %{buildroot}%{_datadir}/edk2/aarch64
install -d %{buildroot}%{_datadir}/AAVMF

# Каноническое место: /usr/share/edk2/aarch64 (реальные файлы)
install -m 0644 AAVMF/QEMU_EFI.fd                 %{buildroot}%{_datadir}/edk2/aarch64/
install -m 0644 AAVMF/QEMU_VARS.fd                %{buildroot}%{_datadir}/edk2/aarch64/
install -m 0644 AAVMF/QEMU_EFI.silent.fd          %{buildroot}%{_datadir}/edk2/aarch64/
install -m 0644 AAVMF/QEMU_EFI.verbose.fd         %{buildroot}%{_datadir}/edk2/aarch64/
test -e AAVMF/QEMU_EFI.kernel.fd && install -m 0644 AAVMF/QEMU_EFI.kernel.fd %{buildroot}%_datadir}/edk2/aarch64/ || :
install -m 0644 AAVMF/QEMU_EFI-pflash.raw         %{buildroot}%{_datadir}/edk2/aarch64/
install -m 0644 AAVMF/QEMU_EFI-silent-pflash.raw  %{buildroot}%{_datadir}/edk2/aarch64/
install -m 0644 AAVMF/vars-template-pflash.raw    %{buildroot}%{_datadir}/edk2/aarch64/

# Алиасы: /usr/share/AAVMF (в основном symlink’и на ../edk2/aarch64)
for f in \
  AAVMF_CODE.fd AAVMF_CODE.verbose.fd AAVMF_VARS.fd \
  QEMU_EFI.fd QEMU_EFI.silent.fd QEMU_EFI.verbose.fd QEMU_EFI.kernel.fd \
  QEMU_EFI-pflash.raw QEMU_EFI-silent-pflash.raw \
  QEMU_VARS.fd vars-template-pflash.raw \
; do
  [ -e AAVMF/$f ] || continue
  ln -sf ../edk2/aarch64/$f %{buildroot}%{_datadir}/AAVMF/$f
done

# QEMU firmware descriptors (raw only)
install -m 0644 %{SOURCE50} %{SOURCE51} %{buildroot}%{_datadir}/qemu/firmware/
%endif

%if %{with secureboot}
ln -sf OVMF_VARS.secboot.fd %{buildroot}%{_datadir}/OVMF/OVMF_VARS.ms.fd
ln -sf OVMF_CODE.secboot.fd %{buildroot}%{_datadir}/OVMF/OVMF_CODE.ms.fd
ln -sf OVMF_VARS_4M.secboot.fd %{buildroot}%{_datadir}/OVMF/OVMF_VARS_4M.ms.fd
ln -sf OVMF_CODE_4M.secboot.fd %{buildroot}%{_datadir}/OVMF/OVMF_CODE_4M.ms.fd
%endif


%if %{with ia32}
cp -a ovmf-ia32 %{buildroot}%{_datadir}/edk2/ovmf-ia32
%endif

# QEMU firmware descriptors: ставим только те, которые соответствуют raw/fd
install -m 0644 %{SOURCE46} %{SOURCE47} %{SOURCE48} %{SOURCE44} %{buildroot}%{_datadir}/qemu/firmware/
%if %{with secureboot}
install -m 0644 %{SOURCE43} %{buildroot}%{_datadir}/qemu/firmware/
%if %{with enroll}
install -m 0644 %{SOURCE41} %{buildroot}%{_datadir}/qemu/firmware/
%endif
%endif
%if %{with stateless}
install -m 0644 %{SOURCE49} %{buildroot}%{_datadir}/qemu/firmware/
%endif

# Proxmox-совместимость
mkdir -p %{buildroot}%{_datadir}/pve-edk2-firmware
for f in \
  OVMF_CODE.fd OVMF_VARS.fd \
  OVMF_CODE_4M.fd OVMF_VARS_4M.fd \
  OVMF_CODE.secboot.fd OVMF_VARS.secboot.fd \
  OVMF_CODE_4M.secboot.fd OVMF_VARS_4M.secboot.fd \
  OVMF_CODE.ms.fd OVMF_VARS.ms.fd \
  OVMF_CODE_4M.ms.fd OVMF_VARS_4M.ms.fd \
  OVMF.amdsev.fd OVMF.inteltdx.fd MICROVM.fd \
; do
  [ -e %{buildroot}%{_datadir}/OVMF/$f ] || continue
  ln -sf ../OVMF/$f %{buildroot}%{_datadir}/pve-edk2-firmware/$f
done

%if %{with aavmf}
# Proxmox ARM64 UEFI ожидает AAVMF_CODE.fd/AAVMF_VARS.fd в pve-edk2-firmware
for f in AAVMF_CODE.fd AAVMF_VARS.fd; do
  [ -e %{buildroot}%{_datadir}/AAVMF/$f ] || continue
  ln -sf ../AAVMF/$f %{buildroot}%{_datadir}/pve-edk2-firmware/$f
done
%endif

%check
%if %{with secureboot}
%if %{with enroll}
virt-fw-vars --input OVMF/OVMF_VARS.secboot.fd --print | grep -q "SecureBootEnable.*ON"
%endif
%endif

%files
%license License.txt
%license OvmfPkg/License.txt
%license License-History.txt
%license CryptoPkg/Library/OpensslLib/openssl/LICENSE.txt
%{_bindir}/DevicePath
%{_bindir}/EfiRom
%{_bindir}/GenCrc32
%{_bindir}/GenFfs
%{_bindir}/GenFv
%{_bindir}/GenFw
%{_bindir}/GenSec
%{_bindir}/LzmaCompress
%{_bindir}/LzmaF86Compress
%{_bindir}/TianoCompress
%{_bindir}/VfrCompile
%{_bindir}/VolInfo

%dir %{_datadir}/edk2
%{_datadir}/edk2/BuildEnv
%{_datadir}/edk2/Conf
%{_datadir}/edk2/Scripts

%files ovmf
%doc OvmfPkg/README
%{_datadir}/OVMF
%dir %{_datadir}/pve-edk2-firmware
%{_datadir}/pve-edk2-firmware/OVMF*
%{_datadir}/pve-edk2-firmware/MICROVM.fd
%{_datadir}/edk2/ovmf
%{_datadir}/qemu/firmware/*edk2-ovmf*-x64*.json


%if %{with aavmf}
%files -n edk2-aarch64
%dir %{_datadir}/AAVMF
%{_datadir}/AAVMF/*

%dir %{_datadir}/edk2/aarch64
%{_datadir}/edk2/aarch64/*

%{_datadir}/qemu/firmware/*edk2-aarch64*raw*.json

%{_datadir}/pve-edk2-firmware/AAVMF_CODE.fd
%{_datadir}/pve-edk2-firmware/AAVMF_VARS.fd
%endif

%if %{with ia32}
%files ovmf-ia32
%{_datadir}/edk2/ovmf-ia32
%{_datadir}/qemu/firmware/*edk2-ovmf-ia32*.json
%endif

%files efi-shell
%{_prefix}/lib64/efi/shell.efi

%files tools-doc
%doc BaseTools/UserManuals/*.rtf

%changelog
* Wed Dec 31 2025 NiceOS Team <niceos@ncsgp.ru> - %{GITDATE}-1
- Initial build for NiceOS
