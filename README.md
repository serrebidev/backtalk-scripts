# Backtalk scripts

JavaScript ports of SandFly screen reader scripts, for the [Backtalk](https://github.com/trypsynth/backtalk) screen reader for Android. SandFly is a fork of Backtalk, but its scripts are written in Lua against a different script API, so they can't be installed in Backtalk as they are. Each script here does everything the SandFly original does. Scripts that need something Backtalk's script API can't do yet are not here; see [Not ported yet](#not-ported-yet).

[![Join SerrebiProjects on Telegram](https://img.shields.io/badge/Telegram-SerrebiProjects-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/SerrebiProjects)

**Questions, bugs, or release news?** Join the [SerrebiProjects Telegram group](https://t.me/SerrebiProjects), the fastest place to get help.

More serrebi projects: [projects.serrebiradio.com](https://projects.serrebiradio.com)

All text is in English, including the scripts that were written in Russian.

## Install

The scripts need Backtalk build 395 or newer, on a phone or tablet. Backtalk can't run scripts on a TV or watch.

1. In Backtalk settings, go to **Apps** > **Scripts** > **Script sources**.
2. Choose **Add source**, and enter `github.com/serrebidev/backtalk-scripts`.
3. Open the source, and choose a script to install.

## Scripts

Before porting a SandFly script, check [Backtalk’s default script source](https://github.com/trypsynth/backtalk-scripts) and other known Backtalk sources. If a native script covers the same features and fixes as the current SandFly script, list it here with a link to its original source so users can get updates there. Keep older native versions out of the install list. If the current SandFly version still needs a missing API, keep any complete port of an earlier version available.

See [Native Backtalk scripts](NATIVE-SCRIPTS.md) for the daily catalog, sorted newest first.

The daily updater asks Muse to compare changed Dialect, WhatsApp, and YouTube sources. An independent review and JavaScript syntax checks gate proposed fixes. Changes that pass are committed and released automatically.

### Native scripts with matching features

- Dialect keypad supports lift to activate and configurable long presses. Use the verified install link in the [native script catalog](NATIVE-SCRIPTS.md).

### Ported from Justin Harris's scripts

From [jharris171185/sandfly-scripts](https://github.com/jharris171185/sandfly-scripts).

| Script | App | What it does |
| --- | --- | --- |
| [Facebook Actions and Skip](facebook-actions-skip.js) | Facebook | Swipe up or down on a post to cycle its actions (Like, React, Comment, Share and the rest), then double-tap to run the one you picked. Backtalk+J, or a two- or three-finger swipe right, skips stories, reels and People You May Know to the next post. |
| [Phone Actions and Switch](phone-actions-switch.js) | Google Phone and Google Contacts | iOS-style lists: swipe right or left moves entry to entry without stopping on the buttons inside, swipe down or up cycles the entry's actions, double-tap calls or runs the picked action. A three-finger swipe left or right switches between Recents and Contacts. |
| [WaveSmith Swipes](wavesmith-swipes.js) | WaveSmith | While audio plays and the waveform has focus: swipe left rewinds, right fast-forwards, up zooms in, down zooms out. Untested, as the original. |

### Ported from Aaron Hewitt's scripts

From [aaron-gh/sandfly-scripts](https://github.com/aaron-gh/sandfly-scripts), under the Apache License 2.0.

| Script | App | What it does |
| --- | --- | --- |
| [Google Messages conversation actions](google-messages-actions.js) | Google Messages | Pin, Mark as unread, Archive, Delete, Snooze, Block and Add contact are in each conversation's Actions menu. By Surendra. |
| [Keyboard voice typing gesture](keyboard-voice-gesture.js) | All apps | While the keyboard is open, a two-finger double tap presses the keyboard's voice typing key. By Surendra. |
| [WhatsApp messages (3.5)](whatsapp-messages-plus.js) | WhatsApp | Each message in a chat is one item: sender, content, the message it replies to, and time. Its buttons are in its Actions menu. This is version 3.5; Backtalk's own script source has the older 1.1, so turn that one off while this one is on. |

### Ported from the WAM Agents scripts

From [magiyastraha-tech/sandfly-scripts](https://github.com/magiyastraha-tech/sandfly-scripts), translated from Russian to English.

| Script | App | What it does |
| --- | --- | --- |
| [YMusic: title and time](ymusic-video-rows.js) | YMusic | Video rows say only the title and time; channel, views and date are in the Actions menu, with the More button. Focus goes to the New section when the app or the Subscriptions tab opens. Works with YMusic in English or Russian. |
| [Translator](translator.js) | All apps | From the Backtalk menu, translates the text in focus into any language: favorite languages, or all languages with search. The translation goes back into the edit field, to the clipboard, or into a window. The text is sent to Google Translate. |

### Ported from shpak's scripts

From [shpak1704/sandfly-scripts](https://github.com/shpak1704/sandfly-scripts), under the Apache License 2.0.

- [EasyWay board numbers and map](easyway-bort.js) adds the vehicle number to the route and moves the next vehicle's arrival time to the arrival swipe stop. It skips map markers and can hide the map. It recognizes the Ukrainian EasyWay interface.

## Not ported yet

These need things Backtalk's script API doesn't have yet: touching the screen, recognizing text in a screenshot, keys without the Backtalk key (such as plain Ctrl+N or the arrow keys), changing the media volume, or finding items by whether they scroll, can be long-pressed or are headings. They will be ported when Backtalk can do them, so that no port does less than its original.

| Script | From | Needs |
| --- | --- | --- |
| Play Protect Install | Justin Harris | Touching the screen and recognizing text, to press the "Install without scanning" link. |
| Thunderbird Keys and Actions | Justin Harris | Plain keys: Ctrl+N, Ctrl+R, Delete, Space and the arrow keys. |
| Jump and Send | Justin Harris | The plain Up and Down arrows in Telegram, and Ctrl+Enter. |
| OpenBubbles messages | Aaron Hewitt | Rules that find items by whether they scroll or can be long-pressed. |
| YouTube video actions | Aaron Hewitt | SandFly 1.8.0 adds desktop player shortcuts, media volume controls, broader row actions and Morphe support. Backtalk’s native 1.5.1 lacks these features. |
| Tele2 account summary | WAM Agents | Recognizing text, for the gigabytes left. |
| Nekogram message actions | WAM Agents | Touching the screen, to record a voice message. |
| WhatsApp messages 3.6 update | Aaron Hewitt | A touch fallback to open the chat profile when the accessibility click fails. The 3.5 port is available above. |
| Translator 2.5 update | WAM Agents | Searching all windows for an edit field and typing text when Android rejects the set-text action. The 2.2 port is available above. |
| Keyhub keys | Aaron Hewitt | Passing every key through to the app. |

Other SandFly sources found on GitHub include [jaxcze/sandfly-scripts](https://github.com/jaxcze/sandfly-scripts), [silak-blindzone/sandfly-scripts](https://github.com/silak-blindzone/sandfly-scripts), and [MHS-Softwares/Scripts-MHS-para-Sandfly](https://github.com/MHS-Softwares/Scripts-MHS-para-Sandfly). They contain SandFly Lua scripts.

## Credits

The scripts are by their original authors, named in each file and in the tables above. The ports to Backtalk's JavaScript API are by serrebi. Aaron Hewitt's scripts, and so their ports, are under the Apache License 2.0, in [LICENSE](LICENSE). The other original repositories have no license; they were shared publicly by their authors to help others, and any author who wants their port taken down can open an issue.

Full credit list: [CREDITS.md](CREDITS.md).
