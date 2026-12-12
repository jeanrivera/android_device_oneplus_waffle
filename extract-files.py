#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils:../../../hardware/oplus/extract-utils-ext python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils_oplus import (
    add_generated_thermal_engine_config,
)

import json
from Crypto.Cipher import AES

import json
from Crypto.Cipher import AES

namespace_imports = [
    'hardware/oplus',
    'hardware/pixelworks/interfaces',
    'hardware/qcom-caf/sm8650',
    'vendor/oneplus/sm8650-common',
    'vendor/qcom/opensource/commonsys-intf/display',
]

# Oplus camera config decryption & patching
KEY = bytes.fromhex("6f2170406c247525535e4326412a4d28")
MAGIC = b"\x01\x01"
HEADER_LEN = 4
FOOTER_LEN = 4

def decrypt_oplus_config(blob: bytes) -> bytes:
    """Decrypt an encrypted Oplus camera config blob (must start with 01 01)."""
    ct = blob[HEADER_LEN:len(blob) - FOOTER_LEN]
    pt = AES.new(KEY, AES.MODE_ECB).decrypt(ct)
    pad_len = pt[-1]
    if 1 <= pad_len <= 16:
        pt = pt[:-pad_len]
    return pt

def get_plain_config_bytes(file_path: str) -> bytes:
    """
    Read the config file from disk. If it starts with the encryption magic,
    decrypt it; otherwise return the raw bytes (already plaintext).
    """
    with open(file_path, 'rb') as f:
        raw = f.read()
    if raw[:2] == MAGIC:
        return decrypt_oplus_config(raw)
    return raw

def update_vendor_tag(ctx, file, file_path, vendor_tag, new_value, type_str="Byte", count="1"):
    """
    Generic helper: get plaintext config, find or add a vendor tag, set its Value,
    and write back as plaintext JSON.
    """
    plain_bytes = get_plain_config_bytes(file_path)
    config = json.loads(plain_bytes.decode('utf-8'))

    found = False
    for entry in config["file_data"]:
        if entry.get("VendorTag") == vendor_tag:
            entry["Value"] = new_value
            entry["Type"] = type_str
            entry["Count"] = count
            found = True
            break

    if not found:
        config["file_data"].append({
            "VendorTag": vendor_tag,
            "Type": type_str,
            "Count": count,
            "Value": new_value
        })

    with open(file_path, 'w') as f:
        json.dump(config, f, indent=2, separators=(',', ': '))

# Disable "Liquid Glass" design
def set_cross_window_blur_zero(ctx, file, file_path, *args, **kwargs):
    update_vendor_tag(ctx, file, file_path, "com.oplus.camera.support.cross.window.blur", "0")

def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'com.qti.sensor.lyt808',
        'libarcsoft_triple_sat',
        'libarcsoft_triple_zoomtranslator',
        'libdualcam_optical_zoom_control',
        'libdualcam_video_optical_zoom',
        'libhwconfigurationutil',
        'libpwirisfeature',
        'libpwirishalwrapper',
        'libtriplecam_optical_zoom_control',
        'libtriplecam_video_optical_zoom',
    ): lib_fixup_vendor_suffix,
}

blob_fixups: blob_fixups_user_type = {
    'odm/etc/camera/CameraHWConfiguration.config': blob_fixup()
        # Expose AUX cameras
        .regex_replace('SystemCamera =  0;  0;  0;  1;  0; 1;', 'SystemCamera =  0;  0;  0;  0;  0; 0;'),
    (
        'odm/etc/libnfc-mtp-SN220.conf_22825',
        'odm/etc/libnfc-mtp-SN220.conf_22877',
    ): blob_fixup()
        .regex_replace('(NXPLOG_.*_LOGLEVEL)=0x03', '\\1=0x02')
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'odm/lib64/libAlgoProcess.so': blob_fixup()
        .replace_needed('android.hardware.graphics.common-V3-ndk.so', 'android.hardware.graphics.common-V7-ndk.so')
        .replace_needed('android.hardware.graphics.common-V4-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
    'odm/lib64/libarcsoft_high_dynamic_range_v4.so': blob_fixup()
        .clear_symbol_version('remote_handle_close')
        .clear_symbol_version('remote_handle_invoke')
        .clear_symbol_version('remote_handle_open')
        .clear_symbol_version('remote_register_buf')
        .clear_symbol_version('remote_register_buf_attr'),
    (
        'odm/lib64/libCOppLceTonemapAPI.so',
        'odm/lib64/libSuperRaw.so',
        'odm/lib64/libYTCommon.so',
        'odm/lib64/libyuv2.so',
    ): blob_fixup()
        .replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    (
        'odm/lib64/libdisplaycolorfeature.so',
        'odm/lib64/libdisplayfossfeature_nature.so',
        'vendor/lib64/libdpps.so',
        'vendor/lib64/libsnapdragoncolor-manager.so',
    ): blob_fixup()
        .replace_needed('libtinyxml2.so', 'libtinyxml2-v34.so'),
    (
        'odm/lib64/libEIS.so',
        'odm/lib64/libEISLive.so',
        'odm/lib64/libHIS.so',
        'odm/lib64/libOGLManager.so',
        'odm/lib64/libOPAlgoCamFaceBeautyCap.so',
    ): blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock')
        .replace_needed('libui.so', 'libui-stock.so'),
    'vendor/etc/libnfc-nci.conf': blob_fixup()
        .regex_replace('NFC_DEBUG_ENABLED=1', 'NFC_DEBUG_ENABLED=0'),
    'vendor/lib64/libcwb_qcom_aidl.so': blob_fixup()
        .add_needed('libui_shim.so'),
    'vendor/lib64/libcamera2ndk_vendor.so': blob_fixup()
        .replace_needed('android.frameworks.cameraservice.device-V1-ndk.so', 'android.frameworks.cameraservice.device-V3-ndk.so')
        .replace_needed('android.frameworks.cameraservice.service-V1-ndk.so', 'android.frameworks.cameraservice.service-V3-ndk.so'),
    (
        'odm/lib64/libpwirishalwrapper.so',
        'vendor/lib64/libpwirishalwrapper.so',
    ): blob_fixup()
        .replace_needed('android.hardware.graphics.composer3-V2-ndk.so', 'android.hardware.graphics.composer3-V3-ndk.so'),
    (
        'odm/lib64/camera/components/com.oplus.node.mvgsat.so',
        'odm/lib64/camera/components/com.oplus.node.sstabphoto.so',
        'odm/lib64/hw/camera.oemlayer.so',
        'odm/lib64/libmvgcommon.so',
        'odm/lib64/libsharebuffer_impl.so',
        'vendor/lib64/camera/components/com.qti.node.dewarp.so',
    ): blob_fixup()
        .replace_needed('libui.so', 'libui-stock.so'),
    'vendor/lib64/libui-stock.so': blob_fixup()
        .replace_needed('android.hardware.graphics.common-V4-ndk.so', 'android.hardware.graphics.common-V7-ndk.so'),
    'odm/etc/camera/config/oplus_camera_config': blob_fixup()
        .call(set_cross_window_blur_zero),
}  # fmt: skip

module = ExtractUtilsModule(
    'waffle',
    'oneplus',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    add_firmware_proprietary_file=True,
)

add_generated_thermal_engine_config(
    module,
    horae_target_config='system_ext/etc/horae/horae_SM8650.conf',
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'sm8650-common', module.vendor
    )
    utils.run()
