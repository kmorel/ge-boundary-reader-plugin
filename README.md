# GENESIS Boundary Reader Plugin for ParaView

This repository contains a simple plugin for loading boundary surfaces written
to Fides format from GE GENESIS simulations. The plugin is written in Python, so
it can easily be used with prebuilt ParaView binaries. This plugin has been
tested with ParaView 6.1.

This plugin works by installing a new reader named **GENESIS Boundary Collection
Reader**. The new reader behaves much like the Fides reader except that it seeks
out nearby files for the typical boundary surface files. When GENESIS writes the
boundary surfaces, it writes a json file for each boundary, and you will see the
name of each boundary in the filename (e.g., `AIRFOIL`, `BOTTOM`, `TOP`, etc.).

## Installation

1. Download the [ge-boundary-reader-plugin.py] file to your local filesystem.
   ParaView will need to load this file every time it loads the plugin, so place
   the file someplace where it can live indefinitely. (Consider cloning the git
   repo to make updates easy.)

2. Start ParaView and open the **Plugin Manager** (i.e., **Tools** → **Manage
   Plugins...**).

3. Click the **Load New...** button, which will bring up a file browser.
   Navigate to and open the [ge-boundary-reader-plugin.py] file you previously
   saved. Once loaded, you will see a plugin named **ge-boundary-reader-plugin**
   in the list of plugins with the status of **Loaded**.

   ![](docs/images/plugin-loaded.png)

4. Close the **Plugin Manager** and select **Open...** to open a file as normal.
   Navigate to the boundary files and open _one_ of them. (It does not matter
   which one.)

   ![](docs/images/open-file.png)

5. After opening the file, you will be presented with another dialog box to
   select which reader to use to open the file. There will be at least two
   readers in this list: **FidesJSONReader** is the Fides reader that comes with
   ParaView. **GENESIS Boundary Collection** is the reader provided by this
   plugin. Select **GENESIS Boundary Collection** and click **OK**.

   ![](docs/images/select-reader.png)

6. Click **Apply** as normal and the boundary sources will be loaded.

As with any assembly, you can inspect the blocks with ParaView's **MultiBlock
Inspector** (**View** → **MultiBlock Inspector**).

## Reloading

The plugin must be loaded each time ParaView is run. The instructions above can
be repeated, but ParaView remembers the location of the plugin to simplify
reloading. Open the **Plugin Manager** (**Tools** → **Manage Plugins...**) and
find **ge-boundary-reader-plugin** in its list. Select the plugin by clicking
on it and click the **Load Selected** button.

## Automatically Loading

ParaView can automatically load the plugin when it launches. To set this up,
Open the **Plugin Manager** (**Tools** → **Manage Plugins...**) and find
**ge-boundary-reader-plugin** in its list. Click the `>` next to the entry to
open up the plugin details. Click the checkbox next to `Auto Load` to
automatically load this plugin on subsequent loads of ParaView.

![](docs/images/autoload.png)

[ge-boundary-reader-plugin.py]: ge-boundary-reader-plugin.py
