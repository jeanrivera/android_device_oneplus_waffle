#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

# AAPT
PRODUCT_AAPT_CONFIG := normal
PRODUCT_AAPT_PREF_CONFIG := xxxhdpi

# UDFPS: build the SystemUI icon/animation packages
# (vendor/extras/themes/themes.mk gates UdfpsIcons/UdfpsAnimations on this)
TARGET_HAS_UDFPS := true

# Alert slider
PRODUCT_PACKAGES += \
    KeyHandler \
    tri-state-key-calibrate

# Audio
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/audio/audio_policy_volumes.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_policy_volumes.xml \
    $(LOCAL_PATH)/configs/audio/default_volume_tables.xml:$(TARGET_COPY_OUT_VENDOR)/etc/default_volume_tables.xml

# Boot animation
TARGET_SCREEN_HEIGHT := 3216
TARGET_SCREEN_WIDTH := 1440

# Display
# OplusMemc: not in our tree (upstream ships the app with their blob set).
# The oplus_memc soong config below stays; it is inert without the package.

PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/display/displayconfig.xml:$(TARGET_COPY_OUT_VENDOR)/etc/displayconfig/display_id_4630946450791512195.xml \
    $(LOCAL_PATH)/configs/display/sdm_display_resolution_extn.xml:$(TARGET_COPY_OUT_VENDOR)/etc/display/sdm_display_resolution_extn.xml

$(call soong_config_set_bool,oplus_memc,enabled,true)
$(call soong_config_set_bool,qtidisplay,legacy_cwb_config,true)
$(call soong_config_set,qtidisplay,pxlw_sm8650_vendor_namespace,vendor/oneplus/waffle)
$(call soong_config_set_bool,qtidisplay,pxlw_hw_iris7,true)

# Fingerprint
$(call soong_config_set_bool,qtidisplay,oplus_udfps,true)

# Sensors
# The fusionlight ALS SubHAL samples the screen through vendor.lineage.oplus_als
# instead of the QTI CWB client, which crashes the OSS composer (the stock
# libsdmextension only implements the OPlus CWB variant).
$(call soong_config_set,oplus_sensors,uses_als_capture,true)

PRODUCT_PACKAGES += \
    vendor.lineage.oplus_als.service

# Keymint
PRODUCT_PACKAGES += \

# LiveDisplay
$(call soong_config_set_bool,OPLUS_LINEAGE_LIVEDISPLAY_HAL,ENABLE_SE,false)

# Overlays
DEVICE_PACKAGE_OVERLAYS += \
    $(LOCAL_PATH)/overlay-lineage

PRODUCT_PACKAGES += \
    FrameworksResEuicc_EU \
    FrameworksResEuicc_NA \
    KeyHandlerResTarget \
    OPlusFrameworksResTarget \
    OPlusSettingsProviderResTarget \
    OPlusSettingsResTarget \
    OPlusSystemUIResTarget \
    OPlusWifiResTarget

# PowerShare
PRODUCT_PACKAGES += \
    vendor.lineage.powershare-service.oplus

# Regional properties
REGIONAL_PROP_FILES := $(wildcard $(LOCAL_PATH)/properties/*/*.prop)

PRODUCT_COPY_FILES += $(foreach f,$(REGIONAL_PROP_FILES), \
    $(f):$(TARGET_COPY_OUT_ODM)/etc/$(patsubst $(LOCAL_PATH)/properties/%,%,$(f)) \
    $(f):$(TARGET_COPY_OUT_RECOVERY)/root/vendor/odm/etc/$(patsubst $(LOCAL_PATH)/properties/%,%,$(f)))

# BISECT DEBUG: persistent logcat so a crashing system_server can be read from
# recovery (logpersist.start carries logcatd.rc; userdebug-only otherwise).
PRODUCT_PACKAGES += \
    logpersist.start \
    logcatd

# Soong namespaces
# hardware/pixelworks/interfaces is deliberately not built from source here:
# our blob tree (vendor/oneplus/waffle) already ships
# vendor.pixelworks.hardware.display-V2-ndk, and kati aborts with
# "MODULE.TARGET.SHARED_LIBRARIES.vendor.pixelworks.hardware.display-V2-ndk
# already defined" when both exist. Re-add it once the blob is dropped.
PRODUCT_SOONG_NAMESPACES += \
    $(LOCAL_PATH)

# Telephony
PRODUCT_PACKAGES += \
    OplusEsimSwitcher \
    OplusEuicc

PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/android.hardware.telephony.euicc.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/permissions/android.hardware.telephony.euicc.xml

# Touch features
$(call soong_config_set_bool,OPLUS_LINEAGE_TOUCH_HAL,ENABLE_GM,true)

# Vibrator
PRODUCT_PACKAGES += \
    vendor.qti.hardware.vibrator.service

$(call soong_config_set_bool,qti_vibrator,use_effect_stream,true)
$(call soong_config_set,qti_vibrator,effect_lib,libqtivibratoreffect.oplus.waffle)

# WiFi firmware symlinks
PRODUCT_PACKAGES += \
    firmware_wlan_mac.bin_symlink \
    firmware_WCNSS_qcom_cfg.ini_symlink

# Inherit from the common OEM chipset makefile.
$(call inherit-product, device/oneplus/sm8650-common/common.mk)

# Inherit from the proprietary files makefile.
$(call inherit-product, vendor/oneplus/waffle/waffle-vendor.mk)

# Camera (Oplus camera port)
$(call inherit-product, vendor/oneplus/camera-waffle/camera-waffle.mk)
# Dolby Atmos UI (Lunaris DAX3 port)
PRODUCT_PACKAGES += \
    LunarisDolby
