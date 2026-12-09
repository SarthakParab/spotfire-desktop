//@ pragma UseQApplication
import Quickshell
import qs.modules.shell

ShellRoot {
    Variants {
        model: Quickshell.screens
        StatusBar { required property var modelData; screen: modelData }
    }
}
