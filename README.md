# USF4 Trial Editor

A Windows application for creating and editing character trials in Ultra Street Fighter IV.

Build your own combos, time yourself and challenge your friends.

## Screenshots

### Trial Editor
![Trial Editor](screenshots/editor.PNG)

### Expanded Trial Selection
![Expanded Trial Selection](screenshots/trial_menu.PNG)

### Expanded In-Game Trial HUD
![Expanded Trial HUD](screenshots/trial_game.PNG)

### Demo
- Initial Demo: https://www.youtube.com/watch?v=1Fj4ScqiM5A
- Custom Opponent: https://www.youtube.com/watch?v=-Q7qADVek8Y


## Features

- Uses original USF4 trial system.
- Edit all 24 Evil Ryu trials.
- Create custom combo sequences using a built-in move library.
- Add, remove, replace and reorder moves.
- Configure Ultra selection and opponent stance.
- Select custom opponents for individual trials.
- Expanded trial interface supporting up to 16 displayed moves.
- Save and load custom trial projects, including opponent settings.
- Share project files with your friends and challenge them.
- Install custom trials directly into the game.
- Automatically back up original game files.
- Restore original trials and interface files.

## Supported Characters

| Character        | Trial Editing | Custom Opponent Selection |
| ---------------- | ------------- | ------------------------- |
| Evil Ryu         | Supported     | Supported                 |
| Remaining roster | Unsupported   | Available as opponents    |

## Installation

1. Download the latest release from GitHub Releases.
2. Extract the release archive.
3. Launch `USF4-TrialEditor.exe` from the extracted folder.
4. Select your game installation directory:
   `steamapps/common/Super Street Fighter IV - Arcade Edition`
5. Allow the editor to back up the original game files.

## Usage

1. Select a trial to edit.
2. Build your custom combo using the move library.
3. Configure the trial settings.
4. Save your project if you wish to edit it later.
5. Close Ultra Street Fighter IV before installing custom trials.
6. Select **Install Custom Trials**.
7. For trials containing more than eight moves, select **Install Expanded UI**.
8. Launch the game and enter Ultra Trial Mode.

## Custom Opponents

Introduced in v1.0.1, custom opponents allow you to practice your trials against different characters instead of Dan.

1. Select a trial in the editor.
2. Choose your desired opponent from the Opponent dropdown.
3. Launch Ultra Street Fighter IV.
4. Navigate to Evil Ryu's offline Ultra Trial selection menu.
5. Select **Start Runtime** in the editor.
6. Enter your configured trial.

**The runtime must remain active to apply custom opponents when entering trials.**

**The runtime is only for opponents, refer to Usage for the other features**

### Important Notes

- Restart the runtime after changing opponent settings.
- Return to the trial selection menu between attempts.
- Using the in-game Next Trial option retains the currently loaded opponent.
- Selecting Dan restores the default opponent behaviour for that trial.
- Custom opponent settings are saved alongside your trial project.
- The runtime is intended exclusively for offline Ultra Trials.
- Select **Stop Runtime** when you have finished using custom opponents.

## Restoring the Original Game

Stop the runtime, close the game and use the editor's restoration options:

- **Restore Original Trials**
- **Restore Original UI**

The editor uses locally stored backups to restore the original files.

## Compatibility and Limitations

- Designed for the Steam version of Ultra Street Fighter IV on Windows.
- Version 1.0.1 currently supports editing Evil Ryu trials only.
- The expanded trial HUD and selection interface display up to 16 moves.
- The pause menu does not expand.
- Custom opponents require the runtime to be active.
- The runtime verifies the game executable before accessing game memory. Unsupported executable versions are rejected.
- Offline Ultra Trial mode must be selected manually.
- Custom opponent detection relies on live memory polling, meaning transitions may occasionally be missed.

## Future Versions

- Support for the entire character roster.
- Expanded move libraries.
- Additional trial configuration options.
- Improved runtime stability and status feedback.
- Expanded pause menu.
- Further UI improvements.

## Technical Overview

The editor modifies the game's CLG trial data and applies compact binary patches to the trial interface using the user's existing game files.

Custom opponent functionality uses live process memory inspection and modification. The runtime dynamically locates the game's TrialMode object and monitors event transitions to identify trial entry before applying the configured opponent.

The runtime validates game objects and verifies the supported executable using SHA-256.

No permanent modifications to the game executable are required.

Built with Python, Tkinter and PyInstaller.

## Disclaimer

This is an unofficial, community-developed modding tool and is not affiliated with or endorsed by Capcom.

Street Fighter and its characters belong to their respective copyright holders.

Custom opponent functionality modifies live game memory and is intended exclusively for offline use.

Use this tool at your own discretion.

## Version History

### v1.0.1 — Custom Opponents

- Added custom opponent selection.
- Added runtime start and stop controls.
- Added opponent configuration to project files.
- Maintained compatibility with existing v1.0.0 project files.
- Added game executable verification.
- Added event transition validation to prevent unintended opponent changes when leaving trial selection.

### v1.0.0 — Initial Release

- Custom Evil Ryu trial editing.
- Expanded trial interface.
- Project saving and loading.
- Game file installation, backup and restoration.
