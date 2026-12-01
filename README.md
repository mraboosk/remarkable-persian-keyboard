# Persian keyboard for reMarkable 2

صفحه‌کلید فارسی برای reMarkable 2

A Persian (Farsi) on-screen keyboard for the reMarkable 2, added to the stock keyboard as an
[Xovi](https://github.com/asivery/xovi) patch. Pick **فارسی** from the keyboard's normal language
menu (the globe key); pick another language there to switch back.

![Persian keyboard: main layout, holding ا, and the diacritics popup](docs/preview.png)

## What you get

- Standard Persian layout (ISIRI 9147 letter positions, as on iOS and Gboard), with Persian ی and ک.
- **نیم‌فاصله** (half-space, ZWNJ) key next to space.
- Hold a key for its variants, like on a phone; a small grey letter in the corner shows which keys have them:
  ا → آ أ إ ء ٱ · ی → ئ ي ى · و → ؤ · ه → ۀ هٔ ة · ک → ك · ت → ة · `.` → ، ؛ ؟ ! « » :
- Diacritics key (ـَـِ): َ ِ ُ ً ٍ ٌ ّ ْ ٔ ٰ
- ۱۲۳ page with Persian digits and punctuation, backspace that repeats while held, enter.
- The stock keyboard and all other languages are unchanged.

## Requirements

- reMarkable 2 on OS **3.29.1.0**. The installer checks the firmware and refuses anything else, because a
  patch built for another version can stop the interface from starting.
- [Xovi](https://github.com/asivery/rm-xovi-extensions) with `qt-resource-rebuilder`, and its hash table
  built once (`~/xovi/rebuild_hashtable` on the tablet).
- SSH access over USB (the root password is under Settings > General > Help > Copyrights and licenses).

## Install

On your computer (macOS or Linux), with the tablet awake and connected by USB:

```sh
git clone https://github.com/mraboosk/remarkable-persian-keyboard
cd remarkable-persian-keyboard
sh install.sh
```

It copies the patch (and the Vazirmatn font if no Persian font is installed), then restarts the tablet
interface through Xovi. Run it again to update; a different earlier copy is backed up to `/home/root`.

Remove it with `sh install.sh remove`. Another address: `sh install.sh install 192.168.1.20`.

The installer logs in with the password only. It disables the SSH agent, key authentication and agent
forwarding, and does not read your ssh config files.

Xovi is tethered: after a reboot the tablet runs stock until `~/xovi/start` runs again, and the keyboard
comes back with it.

## How it works

`src/mana-persian-keyboard.qmd` is a [qmldiff](https://github.com/asivery/qmldiff) patch for
`/qt/qml/xofm/modules/virtualkeyboard/qml/KeyboardPanel.qml`:

- it appends `فارسی` to the language menu's model (`KeyboardLanguageSelect`) and handles that choice;
  every other language goes through the stock code path;
- it inserts a QML panel over the stock keys while Persian is selected; keys call the stock
  `virtualKeyboard.insertText` / `triggerBackspace`, so text goes wherever the stock keyboard would type.

`tablet/mana-persian-keyboard.qmd` is the same patch with identifiers hashed against the 3.29.1.0 hash
table, which is what Xovi loads.

## Other firmware versions

Not supported yet. To try: copy the tablet's hash table and rebuild with qmldiff:

```sh
scp root@10.11.99.1:/home/root/xovi/exthome/qt-resource-rebuilder/hashtab /tmp/hashtab
sh scripts/build.sh /tmp/hashtab
```

If any identifier fails to resolve, the keyboard file changed in that version and the patch needs updating.
Before installing on another version, apply the patch with `qmldiff apply-diffs` to that version's
`KeyboardPanel.qml` and add the firmware's `xochitl` sha256 to `supported` in `tablet/remote.sh`.

## Tests

```sh
pip install PySide6-Essentials
QT_QPA_PLATFORM=offscreen python tests/test_keyboard.py
```

Mounts the patch's QML on a mock of the stock keyboard and checks the language menu entry, typing,
long-press variants, diacritics, half-space, backspace (tap and hold), digits and switching back.

## Credits

- [Vazirmatn](https://github.com/rastikerdar/vazirmatn) font by Saber Rastikerdar, SIL Open Font License
  (`tablet/fonts/OFL.txt`).
- [Xovi, qt-resource-rebuilder and qmldiff](https://github.com/asivery) by asivery.

Unofficial; not affiliated with reMarkable. Use at your own risk.

## License

MIT, except the bundled font (SIL OFL 1.1).
