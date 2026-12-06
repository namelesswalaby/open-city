Open City: the launcher for Windows
===================================

Open City is a free, open-source sandbox game. This zip holds its launcher: one
script, OpenCity.bat, that fetches the game and the Godot engine it runs on, keeps
them up to date, and starts the game. Nothing is installed.

How to start
------------

1. Unzip it first. Right-click the zip, choose "Extract All...", and extract it
   into a folder of its own (your Documents or your Desktop is fine). Do not
   start the launcher from inside the zip: Windows would run it from a temporary
   folder and the game would be fetched into a place that is thrown away.

2. Open the folder and double-click OpenCity.bat.

3. The first start fetches the game and the Godot engine from GitHub (a
   large download, so give it some minutes). A black window says what it is doing. After
   that, each start only checks for a newer version, fetches what changed, and
   starts the game. With no network it starts what you already have.

Everything it fetches goes into a folder "OpenCityFiles" beside OpenCity.bat. To
remove the game, delete the folder you extracted it into.

What Windows may ask, and why
-----------------------------

The launcher is a script downloaded from the internet and is not signed by a
company, so Windows is careful with it. You may see one of these:

- "Windows protected your PC" (SmartScreen). Click "More info", then
  "Run anyway".
- "Open File - Security Warning: The publisher could not be verified." Click
  "Run".
- Your antivirus program may scan the script, or hold it for a moment while it
  does. That is normal for a script that downloads files.

Zipping the launcher means your browser warns less when you download it, but
Windows and antivirus programs still look at what is inside, so the messages
above can still appear. To avoid them you can, before extracting, right-click
the zip, choose Properties, tick "Unblock" and click OK.

You do not have to trust it blindly: OpenCity.bat is plain text. Right-click it
and choose "Edit" (or open it in Notepad) to read every line before you run it.
It downloads only from github.com, and runs nothing but Godot.

More
----

The game, its source and how to play it with friends:
https://github.com/namelesswalaby/open-city
