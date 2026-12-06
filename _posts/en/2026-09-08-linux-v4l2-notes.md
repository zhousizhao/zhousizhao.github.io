---
title: "Linux V4L2 & Media Topology Tracing"
date: 2026-09-08 17:00:00 +0800
categories: Embedded Linux
tags: [Linux, V4L2, Camera, Driver, Rockchip]
excerpt: "Clarifying the roles of video, media, and subdev nodes in Linux V4L2, plus a step-by-step media-ctl workflow for tracing SoC camera pipelines."
alt_url: /posts/2026/09/08/linux-v4l2-notes/
source_hash: 64da245daf037a6f
---
## Video Nodes & Media Subsystem Basics

In the Linux Media subsystem, a camera pipeline is split into three layers: data streaming, topology management, and hardware sub-device control.

### Core Node Roles

- `/dev/videoX`: **Image data stream interface**. Applications request buffers and capture/output video frames via standard V4L2 ioctls.
- `/dev/mediaX`: **Hardware media topology controller**. Describes entities and active links across Sensors, MIPI CSI, ISP, and Scalers.
- `/dev/subdevX`: **Fine-grained hardware control interface**. Configures sensor exposure/gain, MIPI D-PHY formats, ISP cropping/scaling, and output resolution.

> **TL;DR:** `video` moves frames, `media` maps the pipeline, and `subdev` tunes hardware parameters.

## Common Debugging Commands

### 1. Device Enumeration & Info

```bash
# List all registered V4L2 video devices
v4l2-ctl --list-devices

# Check the kernel driver registration name of a node
cat /sys/class/video4linux/video41/name

# Query driver capabilities and card type
v4l2-ctl -d /dev/video23 -D
```

### 2. Topology & Sub-device Inspection

```bash
# Print full entity and link topology of a media controller
media-ctl -d /dev/media1 -p

# Query pad format on a subdev
v4l2-ctl -d /dev/v4l-subdev4 --get-subdev-fmt 0

# Query current frame rate on a subdev
v4l2-ctl -d /dev/v4l-subdev4 --get-subdev-fps 0
```

### 3. Format Negotiation & Frame Capture

```bash
# List supported pixel formats and resolutions
v4l2-ctl -d /dev/video1 --list-formats-ext

# Get current video capture format
v4l2-ctl -d /dev/video23 --get-fmt-video

# Set capture format and resolution
v4l2-ctl -d /dev/video1 --set-fmt-video=width=3840,height=2160,pixelformat=NV12

# Capture 10 raw YUV frames via mmap
v4l2-ctl -d /dev/video1 --stream-mmap=4 --stream-count=10 --stream-to=/tmp/test_cam.yuv
```

## Step-by-Step Pipeline Tracing

On complex embedded SoC camera pipelines (such as Rockchip), you can trace backwards from any `/dev/videoX` node using `media-ctl`.

### Step 1: Query Card Type

```bash
v4l2-ctl -d /dev/video23 -D
```

Example output:

```text
Driver Info:
        Driver name      : rkvpss_v2
        Card type        : rkvpss_scale1
        Bus info         : platform:rkvpss-vir0
        Driver version   : 6.1.157
```

The `Card type` identifies the logical entity as `rkvpss_scale1`.

### Step 2: Locate the Entity in Media Topology

```bash
media-ctl -d /dev/media3 -p
```

Find `rkvpss_scale1`:

```text
- entity 8: rkvpss_scale1 (1 pad, 1 link)
            type Node subtype V4L flags 0
            device node name /dev/video23
        pad0: Sink
                <- "rkvpss-subdev":1 [ENABLED]
```

`/dev/video23` corresponds to `rkvpss_scale1` `pad0 (Sink)`, fed by `"rkvpss-subdev":1`.

### Step 3: Trace Upstream Entities

Inspect `"rkvpss-subdev"`'s upstream source:

```text
- entity 28: rkisp-vir0-sditf (1 pad, 1 link)
             type V4L2 subdev subtype Unknown flags 0
             device node name /dev/v4l-subdev1
        pad0: Source
                [fmt:YUYV8_2X8/3840x2160 field:none colorspace:smpte170m quantization:lim-range]
                -> "rkvpss-subdev":0 [ENABLED]
```

This reveals the pipeline segment:

```text
rkisp-vir0-sditf (/dev/v4l-subdev1)
  -> rkvpss-subdev
    -> rkvpss_scale1 (/dev/video23)
```

### Step 4: Walk Across Media Controllers

Continue checking other media controllers (`/dev/media0`, `/dev/media1`, `/dev/media2`) along active `[ENABLED]` links to trace all the way back to the MIPI CSI-2 D-PHY receiver and camera sensor (e.g. `imx415` or `sc3336`).
