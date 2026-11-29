STAGESCOPE - setup guide

== OPTION B: run on your computer (5 minutes) ==
1. Install Python from python.org (Windows: tick "Add Python to PATH").
2. Unzip this folder anywhere.
3. Windows: double-click Run_StageScope.bat
   Mac: double-click Run_StageScope.command
   (If Mac blocks it: right-click > Open, or run "python3 launch.py" in Terminal.)
4. The first run installs libraries and downloads data (a few minutes). Your browser then opens StageScope.
   Later runs reuse the data if it is under 12 hours old.

== OPTION A: your own website, updated daily (about 20 minutes) ==
1. Create a free account at github.com.
2. Click New repository. Name it stagescope. Choose Public (free Pages needs public; private needs a paid plan).
3. On the new repo page click "uploading an existing file" and drag in ALL files from this folder,
   including the hidden .github folder (if your file picker hides it, enable "show hidden files").
   Click Commit changes.
4. Settings > Pages > Source: "Deploy from a branch", Branch: main, Folder: / (root). Save.
5. Actions tab > "Update StageScope data" > Run workflow (first manual run). Wait for the green tick.
6. Your site: https://YOUR-USERNAME.github.io/stagescope/  (appears a minute or two after Pages is enabled)
   It refreshes itself every weekday at 5:00 pm IST.

== If something fails ==
- NSE blocks the download: get ind_nifty500list.csv from niftyindices.com, save as nifty500.csv next to the scripts
  (for GitHub, upload it to the repo). The scripts use it automatically.
- Yahoo rate limit: just retry later.
- Page shows "synthetic demo data": data.json is missing or the data job has not run yet.
Educational analysis only. Not investment advice.
