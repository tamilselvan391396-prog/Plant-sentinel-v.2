# Upload PHYTO-SENTINEL to GitHub

1. Sign in at https://github.com
2. Select **New repository**.
3. Name it `phyto-sentinel`.
4. Choose Public or Private, then create the repository.
5. Extract this ZIP on your computer.
6. In the new GitHub repository, choose **Add file -> Upload files**.
7. Upload the contents of the extracted `phyto-sentinel-local-wifi` folder
   (upload the files and folders inside it, not an extra enclosing folder).
8. Commit the changes.

## Clone the repository onto Arduino UNO Q

After the repository is uploaded, connect to the UNO Q terminal and run:

```bash
sudo apt update
sudo apt install git -y
cd ~
git clone https://github.com/YOUR_GITHUB_USERNAME/phyto-sentinel.git
cd phyto-sentinel
python3 server.py
```

Replace `YOUR_GITHUB_USERNAME` with your GitHub username.

Find the board's Wi-Fi IP address:

```bash
hostname -I
```

On a phone or computer connected to the same Wi-Fi, open:

`http://BOARD_IP_ADDRESS:8000`

## Important

- This ZIP contains the local dashboard starter and test telemetry sender.
- The Arduino UNO Q sensor/Bridge firmware still needs to be integrated and tested
  with the exact sensor modules and wiring.
- The example `.ino` file is a generic example, not final UNO Q Bridge firmware.
- Keep this dashboard on a trusted private network; the starter server has no login.
- Do not upload API keys, passwords, or other secrets to a public GitHub repository.
