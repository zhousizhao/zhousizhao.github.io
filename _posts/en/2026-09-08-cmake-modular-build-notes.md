---
title: "CMake Cheat Sheet & Modular Build Practices"
date: 2026-09-08 16:30:00 +0800
categories: Tech Stack
tags: [CMake, Build System]
excerpt: "Practical CMake notes covering target-based linking, visibility scopes, GLOB source collection, find_package, add_subdirectory, and cross-compilation sysroots."
alt_url: /posts/2026/09/08/cmake-modular-build-notes/
source_hash: 01ccfafb77d4942e
---
## Library Linking & Visibility Scopes

In CMake, library linking targets prebuilt shared libraries (e.g. `libcjson.so`) or static libraries rather than raw source files.

### Visibility Keywords

- `PRIVATE`: Applied only to the current target; dependencies are not propagated.
- `PUBLIC`: Applied to the current target and propagated to downstream targets.
- `INTERFACE`: Not applied to the current target; only propagated to downstream targets.

### Core Commands in Practice

```cmake
# Legacy approach: global library search paths
link_directories(
    ${CMAKE_SOURCE_DIR}/lib/glibc/libdrm
    ${CMAKE_SOURCE_DIR}/lib/glibc/libcjson
)

# Modern CMake: target-scoped linking
target_link_libraries(${PROJECT_NAME}
    PRIVATE
        lvgl::drivers # ALIAS/IMPORTED target from add_subdirectory
        pthread       # Resolved from system/default paths
        drm
        cjson
)
```

> **Note:**
> * All dependencies listed after `PRIVATE` in `target_link_libraries` inherit that scope.
> * `pthread`, `drm`, and `cjson` are searched in CMake's default system paths and configured link directories.

| Command | Role | Scope | Dependency Propagation |
| --- | --- | --- | --- |
| `link_directories` | Configure library search paths | Global (subsequent targets in current/child dirs) | None; only adds search paths |
| `target_link_libraries` | Link libraries to targets | Target-specific | Propagates compile options & include dirs |

Modern CMake strongly prefers `target_link_libraries` to avoid polluting the global build environment.

## Collecting Sources Across Subdirectories

### CMake Approach

When a module spans multiple nested directories, `file(GLOB ...)` can collect sources in batch:

```cmake
set(LV_DRIVERS_DIR_NAME "lv_drivers")

file(GLOB LV_DRIVERS_SRCS
    ${LVGL_DIR}/${LV_DRIVERS_DIR_NAME}/*.c
    ${LVGL_DIR}/${LV_DRIVERS_DIR_NAME}/wayland/*.c
    ${LVGL_DIR}/${LV_DRIVERS_DIR_NAME}/indev/*.c
    ${LVGL_DIR}/${LV_DRIVERS_DIR_NAME}/gtkdrv/*.c
    ${LVGL_DIR}/${LV_DRIVERS_DIR_NAME}/display/*.c
)

list(APPEND PROJECT_SRCS ${LV_DRIVERS_SRCS})
```

### Makefile (`.mk`) Equivalent

In older projects (such as early `lv_drivers.mk`), `wildcard` is typically used:

```makefile
LV_DRIVERS_DIR_NAME ?= lv_drivers

CSRCS += $(wildcard $(LVGL_DIR)/$(LV_DRIVERS_DIR_NAME)/*.c)
CSRCS += $(wildcard $(LVGL_DIR)/$(LV_DRIVERS_DIR_NAME)/wayland/*.c)
CSRCS += $(wildcard $(LVGL_DIR)/$(LV_DRIVERS_DIR_NAME)/indev/*.c)
CSRCS += $(wildcard $(LVGL_DIR)/$(LV_DRIVERS_DIR_NAME)/gtkdrv/*.c)
CSRCS += $(wildcard $(LVGL_DIR)/$(LV_DRIVERS_DIR_NAME)/display/*.c)
```

> `wildcard` expands `*.c` matches into a list of file paths (e.g. `./third_party/lvgl/lv_drivers/display/lv_display_ili9341.c`).

## Package Discovery: `find_package`

`find_package` locates external libraries in the system or SDK and exports variables or imported targets:

```cmake
find_package(SDL2)
find_package(SDL2_image)

include_directories(${SDL2_INCLUDE_DIRS} ${SDL2_IMAGE_INCLUDE_DIRS})
```

Commonly exported variables:

| Variable | Description |
| --- | --- |
| `<PKG>_INCLUDE_DIRS` | Header search paths for `include_directories` / `target_include_directories` |
| `<PKG>_LIBRARIES` | Library files for `target_link_libraries` |
| `<PKG>_FOUND` | Boolean indicating whether the package was found |
| `<PKG>_VERSION` | Detected package version |

## Modular Integration: `add_subdirectory`

`add_subdirectory` integrates a subproject's build tree into the parent project for clean decoupling.

**Top-level `CMakeLists.txt`:**

```cmake
add_subdirectory(c_interface)

# Must explicitly link the target built in the subdirectory
target_link_libraries(${PROJECT_NAME} PRIVATE AIchat-c-interface)
```

**Subdirectory `c_interface/CMakeLists.txt`:**

```cmake
add_library(AIchat-c-interface STATIC
    AIchat_c_interface.cc
)

target_link_libraries(AIchat-c-interface PRIVATE AIChatCore)
```

Calling `add_subdirectory(c_interface)` builds `AIchat-c-interface`, but the main executable must still explicitly link it via `target_link_libraries`.

## Cross-Compilation: `CMAKE_SYSROOT`

`CMAKE_SYSROOT` specifies the target system root directory for cross-compilation, instructing the compiler and linker to resolve headers and shared libraries from the embedded rootfs instead of the host machine.

```cmake
set(CMAKE_SYSROOT "${TOOLCHAIN_DIR}/arm-none-linux-gnueabihf/libc")
```
