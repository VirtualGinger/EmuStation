CXX ?= g++
TARGET := frontend.bin
IMGUI := imgui
IMGUI_REF := v1.91.5

IMGUI_SRC := $(IMGUI)/imgui.cpp $(IMGUI)/imgui_draw.cpp \
             $(IMGUI)/imgui_tables.cpp $(IMGUI)/imgui_widgets.cpp \
             $(IMGUI)/backends/imgui_impl_sdl2.cpp \
             $(IMGUI)/backends/imgui_impl_opengl3.cpp
SRC := home.cpp $(wildcard background/animated_background/*.cpp) $(IMGUI_SRC)
OBJ := $(SRC:%.cpp=build/linux/%.o)

CXXFLAGS ?= -O2
CXXFLAGS += -std=c++17 -Wall -MMD -MP -I$(IMGUI) -I$(IMGUI)/backends -Ibackground/animated_background \
            $(shell pkg-config --cflags sdl2 SDL2_image libcurl)
LDLIBS := $(shell pkg-config --libs sdl2 SDL2_image libcurl) -lGLESv2

.PHONY: all run clean distclean
all: $(TARGET)

$(TARGET): $(OBJ)
	$(CXX) $(OBJ) -o $@ $(LDLIBS)

build/linux/%.o: %.cpp | $(IMGUI)/imgui.h
	@mkdir -p $(dir $@)
	$(CXX) $(CXXFLAGS) -c $< -o $@

$(IMGUI_SRC): | $(IMGUI)/imgui.h ;

$(IMGUI)/imgui.h:
	git clone --depth 1 --branch $(IMGUI_REF) https://github.com/ocornut/imgui.git $(IMGUI)

run: $(TARGET)
	./frontend --windowed

clean:
	rm -rf build/linux $(TARGET)

# Keep the ImGui checkout unless a full dependency reset is intended.
distclean: clean
	rm -rf $(IMGUI)

-include $(OBJ:.o=.d)
