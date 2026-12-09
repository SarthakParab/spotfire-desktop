# Design system
Palette, fonts and sizes live in `config/theme.json` and are mapped onto `modules/core/Theme.qml`. Components in `modules/components/` (SectionTag, Readout, Sparkline) take colours only from `Theme`. Level colours: `Theme.levelColor(value, warnAt, critAt)`.
