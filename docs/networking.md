# Tailscale and remote access

Jeridin's networking contribution was connecting the Raspberry Pi and viewing
devices through Tailscale so the group could reach the camera website remotely.
This was an access path, not a replacement for the Flask server or model runtime.

## Reproduce the connection

1. Install Tailscale on the Pi using its [official Linux instructions](https://tailscale.com/docs/install/linux).
2. Connect the Pi to the intended tailnet using `sudo tailscale up` and complete
   the sign-in in your browser. Credentials stay outside this repository.
3. Install Tailscale on the viewing computer or phone and use an account/device
   allowed to reach the Pi under the tailnet's access policy.
4. Check the Pi's state and address:

   ```bash
   tailscale status
   tailscale ip -4
   ```

5. Start the dashboard on the Pi:

   ```bash
   cd ~/pi-camera-studio
   python3 app.py
   ```

6. On the viewing device, open `http://<PI_TAILSCALE_IP>:8080` using the address
   reported by the Pi. Angle-bracket values are placeholders to replace.

The [official CLI reference](https://tailscale.com/docs/reference/tailscale-cli)
explains the status and address commands.

## SSH and terminal context

Use the Pi's Linux username, not the Windows username:

```powershell
# Run on the Windows computer.
ssh YOUR_PI_USER@YOUR_PI_TAILSCALE_IP
```

Once connected, Linux commands run on the Pi. A Windows path such as
`C:\Users\...\Downloads\...` is not a Pi path. Upload from a separate Windows
PowerShell terminal rather than issuing a Windows-file `scp` command inside SSH.

Normal OpenSSH works over a permitted Tailscale network connection. This guide
does not enable the separate Tailscale SSH feature or change SSH authentication.

## Boundaries

- The Pi still needs a working underlying network connection.
- Tailnet membership and access rules determine which remote devices can reach
  the Pi. Membership alone is not proof that every service/port is permitted.
- The dashboard binds to `0.0.0.0`, so it may also be reachable over the local LAN.
  It does not check whether a request arrived through Tailscale.
- The camera app has no login. Treat reachability as permission to watch, request
  analysis, and play speech through the speaker.
- The model server binds to `127.0.0.1:8081`, keeping its API local to the Pi in
  the supplied startup script.
- No router port forwarding, exit node, subnet router, Funnel, or public camera
  publishing is configured by this project.

Private IPs, authentication keys, tailnet policies, device lists, and login
screenshots are intentionally absent from the public repository.
