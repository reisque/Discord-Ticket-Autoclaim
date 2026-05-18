# 🤖 **COMPLETE SCRIPT COMMANDS**

## 📋 **AUTO-CLAIM**
```
!toggleclaim                    - Enable/disable auto-claim for tickets
!forceclaim                     - Force a manual claim in the current channel
!setdelay <seconds>             - Set delay before claiming (0-30s)
                                  Example: !setdelay 3
!togglepolling                  - Enable/disable periodic verification
!setpolling <seconds>           - Set polling interval (5-60s)
                                  Example: !setpolling 15
```

## 🌐 **SERVER MANAGEMENT**
```
!listservers                    - List all servers with IDs
!addserver <ID>                 - Add server to whitelist
                                  Example: !addserver 123456789012345678
!removeserver <ID>              - Remove server from whitelist
                                  Example: !removeserver 123456789012345678
!clearservers                   - Clear whitelist (works on ALL servers)
```

## 🌐 **PROXIES**
```
!toggleproxy                    - Enable/disable proxy usage
!listproxies                    - List all configured proxies
!addproxy <url>                 - Add a proxy
                                  Example: !addproxy http://123.456.789.0:8080
                                  Example: !addproxy http://user:pass@ip:port
!removeproxy <index>            - Remove proxy by number
                                  Example: !removeproxy 1
!testproxy [index]              - Test specific proxy or all
                                  Example: !testproxy 1
                                  Example: !testproxy (tests all)
!togglerotation                 - Enable/disable automatic proxy rotation
```

## 🔧 **UTILITIES**
```
!ping                           - Show bot latency
!limpar [amount]                - Delete your messages
                                  Example: !limpar 10
                                  Example: !limpar (deletes 10 by default)
!debugticket                    - Show current channel information
!help                           - Show command list
```

---

## 💡 **PRACTICAL USAGE EXAMPLES**

### **Recommended Initial Setup:**
```
!setdelay 1                     # Quick claim
!togglepolling                  # Enable periodic verification
!setpolling 10                  # Check every 10 seconds
```

### **Add Specific Server:**
```
!listservers                    # View server IDs
!addserver 123456789012345678   # Add server
```

### **Configure Proxies:**
```
!addproxy http://123.456.789.0:8080
!addproxy http://user:pass@123.456.789.1:8080
!listproxies                    # View added proxies
!toggleproxy                    # Enable proxies
!testproxy                      # Test all
```

### **Debug/Tests:**
```
!debugticket                    # View channel info
!forceclaim                     # Force manual claim
!ping                           # Test connection
```

### **Cleanup:**
```
!limpar 50                      # Delete your last 50 messages
!clearservers                   # Remove whitelist
```

---

## ⚙️ **CODE SETTINGS (in .py file)**

If you prefer to edit directly in the code before running:

```python
# SERVER WHITELIST
self.allowed_guilds = [
    123456789012345678,  # Server 1 ID
    987654321098765432,  # Server 2 ID
]

# TICKET CHANNEL NAMES
self.ticket_channel_names = ['ticket', 'tickets', 'support', 'help']

# PROXIES
self.proxies_enabled = True  # True or False
self.proxy_list = [
    'http://user:pass@123.456.789.0:8080',
    'http://123.456.789.1:8080',
]

# POLLING
self.polling_enabled = True   # True or False
self.polling_interval = 10    # Seconds

# CLAIM
self.claim_delay = 3          # Seconds
```

---

## 🎯 **OPTIMIZED CONFIGURATION FOR YOUR CASE**

Based on your issue (60s delay for access):

```bash
!setdelay 1           # Instant claim when access is gained
!togglepolling        # Enable polling as backup
!setpolling 10        # Check every 10 seconds
```

---

## 📊 **EXPECTED LOGS**

### **When a ticket is created:**
```
🆕 New ticket channel created: exchange-126096
🔄 Attempt 1/15 to access exchange-126096...
🔄 Attempt 2/15 to access exchange-126096...
...
🔄 Attempt 11/15 to access exchange-126096...
🎫 Message with buttons found in: exchange-126096
🎫 Ticket detected in: exchange-126096
⏳ Waiting 1s...
🎯 Button found: 📜 Claim Ticket
✅ Claim successful!
✅ Access obtained and claim completed!
```

### **On startup:**
```
✅ Connected as YourName (123456789)
📊 Servers: 2
🎫 Auto-claim: Enabled
⏱️ Delay: 1s
🌐 Mode: ALL servers
🌐 Proxies: Disabled
🔄 Polling: Enabled
⏲️ Interval: 10s
🔄 Polling system started
```

---

## 🚀 **QUICK START GUIDE**

1. **Install requirements:**
   ```bash
   pip install discord.py-self aiohttp
   ```

2. **Edit the script:**
   - Set `DISCORD_TOKEN` in your local `.env` file
   - Add server IDs to whitelist (optional)

3. **Run:**
   ```bash
   python script.py
   ```

4. **Configure (in any Discord channel):**
   ```
   !setdelay 1
   !togglepolling
   !setpolling 10
   ```

5. **Test:**
   ```
   !ping
   !debugticket
   ```

---

## ⚠️ **IMPORTANT NOTES**

- **Selfbots are against Discord ToS** - Use at your own risk
- Recommended polling interval: **10-15 seconds** (balance between speed and rate limits)
- The script automatically avoids duplicate processing
- Proxies are optional and recommended only if you're rate limited
- Keep conservative delays to reduce rate-limit risk

---

## 🔒 **PRIVACY & SECURITY**

- Never share your Discord token
- Do not publish proxy credentials. Use only proxies you are authorized to use
- The script only interacts with channels you have access to
- All data is processed locally, nothing is sent to external servers

---

## 🛠️ **TROUBLESHOOTING**

### **Script doesn't detect tickets:**
1. Check if auto-claim is enabled: `!toggleclaim`
2. Enable polling: `!togglepolling`
3. Use debug command in ticket channel: `!debugticket`
4. Check if channel name matches the configured names

### **"403 Forbidden" or "Missing Access" error:**
- This is normal! The script will automatically retry every 6 seconds
- Enable polling for continuous checking: `!togglepolling`

### **Rate limited:**
- Increase polling interval: `!setpolling 20`
- Enable proxies: `!toggleproxy`
- Increase claim delay: `!setdelay 5`

### **Commands not working:**
- Make sure you're typing commands in a channel (not DM)
- Commands only work with YOUR OWN messages
- Check if there are typos in the command

---

## 📝 **COMMAND REFERENCE TABLE**

| Command | Category | Description | Example |
|---------|----------|-------------|---------|
| `!toggleclaim` | Auto-Claim | Toggle auto-claim on/off | `!toggleclaim` |
| `!forceclaim` | Auto-Claim | Force claim in current channel | `!forceclaim` |
| `!setdelay` | Auto-Claim | Set claim delay (0-30s) | `!setdelay 3` |
| `!togglepolling` | Auto-Claim | Toggle polling on/off | `!togglepolling` |
| `!setpolling` | Auto-Claim | Set polling interval (5-60s) | `!setpolling 15` |
| `!listservers` | Servers | List all servers with IDs | `!listservers` |
| `!addserver` | Servers | Add server to whitelist | `!addserver 123456` |
| `!removeserver` | Servers | Remove server from whitelist | `!removeserver 123456` |
| `!clearservers` | Servers | Clear server whitelist | `!clearservers` |
| `!toggleproxy` | Proxies | Toggle proxy usage | `!toggleproxy` |
| `!listproxies` | Proxies | List configured proxies | `!listproxies` |
| `!addproxy` | Proxies | Add a proxy | `!addproxy http://ip:port` |
| `!removeproxy` | Proxies | Remove proxy by index | `!removeproxy 1` |
| `!testproxy` | Proxies | Test proxy(s) | `!testproxy 1` |
| `!togglerotation` | Proxies | Toggle proxy rotation | `!togglerotation` |
| `!ping` | Utilities | Show bot latency | `!ping` |
| `!limpar` | Utilities | Delete your messages | `!limpar 10` |
| `!debugticket` | Utilities | Show channel info | `!debugticket` |
| `!help` | Utilities | Show command list | `!help` |

---

## 🎓 **ADVANCED CONFIGURATION**

### **Multiple Server Setup:**
```python
# In the code, add multiple server IDs:
self.allowed_guilds = [
    123456789012345678,  # Main server
    987654321098765432,  # Secondary server
    456789012345678901,  # Third server
]
```

### **Custom Ticket Channel Names:**
```python
# Add more channel name patterns:
self.ticket_channel_names = [
    'ticket', 'tickets', 
    'support', 'suporte',
    'help', 'ajuda',
    'atendimento', 'service'
]
```

### **Proxy Authentication:**
```python
# Different proxy formats:
self.proxy_list = [
    'http://123.456.789.0:8080',                    # No auth
    'http://username:password@123.456.789.1:8080',  # HTTP with auth
    'socks5://username:password@123.456.789.2:1080', # SOCKS5 with auth
]
```

---

## 🌟 **FEATURES**

✅ **Automatic ticket detection** via multiple methods:
- Channel creation events
- Thread creation events
- Permission change detection
- Periodic polling (backup)

✅ **Smart retry system** - Automatically retries access for up to 90 seconds

✅ **Duplicate prevention** - Won't claim the same ticket twice

✅ **Multi-server support** - Work with whitelist or all servers

✅ **Proxy support** - Use multiple proxies with automatic rotation

✅ **Customizable delays** - Adjust claim speed to your needs

✅ **Debug tools** - Built-in commands to troubleshoot issues

---

**Made with ❤️ for Discord Ticket Automation**

*Version: 2.0 - Last Updated: 2025*