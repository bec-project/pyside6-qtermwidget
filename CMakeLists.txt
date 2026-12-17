cmake_minimum_required(VERSION 3.22)
project(pyside6_qtermwidget LANGUAGES C CXX)

# Shiboken, PySide6 and the Qt kit check come from bec-binding-tools, a build requirement.
include(PySideBinding)
find_package(Qt6 REQUIRED COMPONENTS Core Gui Widgets)

# lxqt-build-tools and qtermwidget build and install inside the build tree, never into the
# system, with the compilers, Qt kit and wheel RPATH of this build.
include(ExternalProject)
set(QTW_SRC "${CMAKE_CURRENT_SOURCE_DIR}/external/qtermwidget")
set(DEPS_PREFIX "${CMAKE_CURRENT_BINARY_DIR}/deps")
pyside_binding_subbuild_cache(SUBBUILD_CACHE
    INSTALL_DIR pyside6_qtermwidget
    PREFIX_PATH "${DEPS_PREFIX}")

ExternalProject_Add(lxqt_build_tools
    SOURCE_DIR "${CMAKE_CURRENT_SOURCE_DIR}/external/lxqt-build-tools"
    BINARY_DIR "${CMAKE_CURRENT_BINARY_DIR}/lxqt-build-tools"
    CMAKE_ARGS -C "${SUBBUILD_CACHE}" "-DCMAKE_INSTALL_PREFIX=${DEPS_PREFIX}")

if(APPLE)
    set(QTW_SONAME "libqtermwidget6.2.dylib")
else()
    set(QTW_SONAME "libqtermwidget6.so.2")
endif()
ExternalProject_Add(qtermwidget_build
    DEPENDS lxqt_build_tools
    SOURCE_DIR "${QTW_SRC}"
    BINARY_DIR "${CMAKE_CURRENT_BINARY_DIR}/qtermwidget"
    CMAKE_ARGS -C "${SUBBUILD_CACHE}" "-DCMAKE_INSTALL_PREFIX=${DEPS_PREFIX}"
    BUILD_BYPRODUCTS "${DEPS_PREFIX}/lib/${QTW_SONAME}")
if(APPLE)
    # qtermwidget sets an absolute install name; the module must find it through @rpath.
    ExternalProject_Add_Step(qtermwidget_build fix_install_name
        DEPENDEES install
        COMMAND install_name_tool -id "@rpath/${QTW_SONAME}" "${DEPS_PREFIX}/lib/${QTW_SONAME}")
endif()

# Its headers exist only after its build step, hence the explicit WRAPPERS below.
file(MAKE_DIRECTORY "${DEPS_PREFIX}/include/qtermwidget6")
add_library(qtermwidget6 SHARED IMPORTED)
set_target_properties(qtermwidget6 PROPERTIES
    IMPORTED_LOCATION "${DEPS_PREFIX}/lib/${QTW_SONAME}"
    IMPORTED_SONAME "${QTW_SONAME}"
    INTERFACE_INCLUDE_DIRECTORIES "${DEPS_PREFIX}/include;${DEPS_PREFIX}/include/qtermwidget6")
add_dependencies(qtermwidget6 qtermwidget_build)

pyside_add_binding(pyside6_qtermwidget
    PACKAGE     pyside6_qtermwidget
    INSTALL_DIR pyside6_qtermwidget
    HEADER      src/qtermwidget_bindings.h
    TYPESYSTEM  src/typesystem_qtermwidget.xml
    WRAPPERS    qtermwidget
    QT_MODULES  Core Gui Widgets
    LINK        qtermwidget6
    BUNDLE      qtermwidget6
    DATA        "${QTW_SRC}/lib/color-schemes" "${QTW_SRC}/lib/kb-layouts"
    STUBS)

install(FILES src/__init__.py DESTINATION pyside6_qtermwidget)
