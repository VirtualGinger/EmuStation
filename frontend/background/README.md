
# Overview
This folder holds the background elements used by the pages of the EmuStation UI. Each section below describes how one background works.

## Animated Background (Home Page)
The home screen draws a procedural wave background entirely on the GPU. No images are used: every pixel is computed by one GLSL fragment shader (`animated_background/shaders/waves.frag.glsl`) from a small block of parameters that the CPU uploads each time the scene is redrawn.

### Files
| File | Responsibility |
| --- | --- |
| `wave_background.h` / `.cpp` | `WaveBackground Class`: <ul><li>shader setup,</li> <li>offscreen target</li><li>frame pacing</li><li>parameter upload</li> <li>drawing</li></ul> Also defines `WaveBackgroundSettings` and `WaveLayerSettings` for customization. |
| `shaders/waves.frag.glsl` | Fragment shader that draws the layers of the background. |
| `gl_functions.h` / `.cpp` | `On Windows:` loads the OpenGL 3.x functions through SDL_GL_GetProcAddress. `On Linux`: it includes `<GLES3/gl3.h>` and `load_gl_functions()` |
| `wave_background_config.h` / `.cpp` | Saves and loads the settings to `background.cfg`. |
| `wave_background_panel.h` / `.cpp` | ImGui settings panel. |

