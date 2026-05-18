from __future__ import annotations

import asyncio
import base64
import json
import os
import random
from typing import Any

import aiohttp
import discord


class TicketAutoClaimer(discord.Client):
    def __init__(self) -> None:
        super().__init__(
            chunk_guilds_at_startup=False,
            guild_subscriptions=False,
            max_messages=1000,
        )
        
        self.auto_claim_enabled = True
        self.claim_delay = 3
        self.ticket_channel_names = ['ticket', 'exchange', 'exchanges', 'support']
        
        # 🔥 SERVER WHITELIST - Add server IDs here
        self.allowed_guilds = [
            # 123456789012345678,  # Example: server ID 1
            # 987654321098765432,  # Example: server ID 2
        ]
        # If the list is empty, all servers are allowed
        
        # 🌐 PROXY SETTINGS
        self.proxies_enabled = False  # Enable/disable proxies
        self.proxy_list = [
            # Format: 'http://user:password@host:port'
            # 'http://user:pass@123.456.789.0:8080',
            # 'http://123.456.789.1:8080',  # Without authentication
            # 'socks5://user:pass@123.456.789.2:1080',  # SOCKS5
        ]
        self.current_proxy_index = 0
        self.proxy_rotation = True  # Rotate proxy on each request
        
        # 🔄 Polling system
        self.polling_enabled = False  # Enable/disable polling
        self.polling_interval = 10  # Interval in seconds
        self.last_checked_messages = {}  # Stores the IDs of the latest checked messages
        
        self.custom_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://discord.com/channels/@me',
            'Origin': 'https://discord.com',
            'X-Discord-Locale': 'en-US',
            'X-Super-Properties': self._generate_super_properties()
        }
        
    def _generate_super_properties(self) -> str:
        props = {
            "os": "Windows",
            "browser": "Chrome",
            "device": "",
            "system_locale": "en-US",
            "browser_version": "130.0.0.0",
            "os_version": "10",
            "release_channel": "stable",
            "client_build_number": 327887,
        }
        return base64.b64encode(json.dumps(props, separators=(',', ':')).encode()).decode()
    
    async def on_ready(self) -> None:
        print(f'✅ Connected as {self.user.name} ({self.user.id})')
        print(f'📊 Servers: {len(self.guilds)}')
        print(f'🎫 Auto-claim: {"Enabled" if self.auto_claim_enabled else "Disabled"}')
        if self.auto_claim_enabled:
            print(f'⏱️ Delay: {self.claim_delay}s')
            if self.allowed_guilds:
                print(f'🔒 Whitelist: {len(self.allowed_guilds)} server(s)')
            else:
                print(f'🌐 Mode: ALL servers')
        print(f'🌐 Proxies: {"Enabled" if self.proxies_enabled else "Disabled"}')
        if self.proxies_enabled and self.proxy_list:
            print(f'📡 Loaded proxies: {len(self.proxy_list)}')
        print(f'🔄 Polling: {"Enabled" if self.polling_enabled else "Disabled"}')
        if self.polling_enabled:
            print(f'⏲️ Interval: {self.polling_interval}s')
            # Starts polling in the background
            self.loop.create_task(self.polling_tickets())
    
    def is_ticket_channel(self, channel: Any) -> bool:
        """Checks whether the channel is a ticket channel"""
        if not channel:
            return False
        
        channel_name = channel.name.lower()
        return any(ticket_name in channel_name for ticket_name in self.ticket_channel_names)
    
    def get_next_proxy(self) -> str | None:
        """Returns the next proxy from the list, with rotation"""
        if not self.proxy_list:
            return None
        
        if self.proxy_rotation:
            proxy = self.proxy_list[self.current_proxy_index]
            self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxy_list)
            return proxy
        else:
            return self.proxy_list[0]  # Always uses the first proxy
    
    async def test_proxy(self, proxy_url: str) -> bool:
        """Tests whether a proxy is working"""
        try:
            connector = aiohttp.TCPConnector()
            timeout = aiohttp.ClientTimeout(total=10)
            
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async with session.get('https://discord.com/api/v9/gateway', proxy=proxy_url) as resp:
                    return resp.status == 200
        except Exception as e:
            print(f"❌ Proxy failed: {proxy_url} - {e}")
            return False
    
    async def click_button(self, message: discord.Message, custom_id: str) -> bool:
        """Clicks a button through the Discord API"""
        try:
            url = f"https://discord.com/api/v9/interactions"
            
            payload = {
                "type": 3,  # MESSAGE_COMPONENT
                "guild_id": str(message.guild.id) if message.guild else None,
                "channel_id": str(message.channel.id),
                "message_id": str(message.id),
                "application_id": str(message.author.id),
                "session_id": self.ws.session_id if hasattr(self, 'ws') else None,
                "data": {
                    "component_type": 2,  # BUTTON
                    "custom_id": custom_id
                }
            }
            
            headers = {
                'Authorization': self.http.token,
                'Content-Type': 'application/json',
                **self.custom_headers
            }
            
            # 🌐 Configures proxy if enabled
            proxy = None
            if self.proxies_enabled and self.proxy_list:
                proxy = self.get_next_proxy()
                if proxy:
                    print(f"📡 Using proxy: {proxy.split('@')[-1] if '@' in proxy else proxy}")
            
            connector = aiohttp.TCPConnector()
            timeout = aiohttp.ClientTimeout(total=30)
            
            async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
                async with session.post(url, json=payload, headers=headers, proxy=proxy) as resp:
                    if resp.status == 204:
                        return True
                    else:
                        text = await resp.text()
                        print(f"❌ Click failed ({resp.status}): {text}")
                        return False
                        
        except Exception as e:
            print(f"❌ Button click failed: {e}")
            return False
    
    async def fetch_and_claim_message(self, channel: Any) -> bool:
        """Fetches the latest channel message and tries to claim it"""
        try:
            # Fetches the latest channel messages
            messages = [msg async for msg in channel.history(limit=5)]
            
            if not messages:
                print(f"⚠️ No messages found in {channel.name}")
                return False
            
            # Searches for a message with buttons
            for message in messages:
                if message.components:
                    print(f'🎫 Message with buttons found in: {channel.name}')
                    
                    # Checks whether this message has already been processed
                    channel_key = f"{channel.guild.id}_{channel.id}"
                    if self.last_checked_messages.get(channel_key) == message.id:
                        return False  # This message has already been processed
                    
                    # Marks it as processed
                    self.last_checked_messages[channel_key] = message.id
                    
                    await self.auto_claim_ticket(message)
                    return True
            
            print(f"⚠️ No message with buttons found in {channel.name}")
            return False
            
        except Exception as e:
            print(f"❌ Error while fetching messages: {e}")
            return False
    
    async def polling_tickets(self) -> None:
        """Periodically checks for new tickets in all channels"""
        print("🔄 Polling system started")
        await asyncio.sleep(5)  # Waits briefly after connecting
        
        while True:
            try:
                if not self.auto_claim_enabled or not self.polling_enabled:
                    await asyncio.sleep(self.polling_interval)
                    continue
                
                for guild in self.guilds:
                    # Checks whitelist
                    if self.allowed_guilds and guild.id not in self.allowed_guilds:
                        continue
                    
                    # Checks text channels
                    for channel in guild.text_channels:
                        if self.is_ticket_channel(channel):
                            try:
                                # Attempts to access the channel
                                messages = [msg async for msg in channel.history(limit=1)]
                                if messages:
                                    msg = messages[0]
                                    # If it has buttons and is recent, within the last 2 minutes
                                    if msg.components:
                                        age = (discord.utils.utcnow() - msg.created_at).total_seconds()
                                        if age < 120:  # 2 minutos
                                            channel_key = f"{guild.id}_{channel.id}"
                                            if self.last_checked_messages.get(channel_key) != msg.id:
                                                print(f'🔍 [Polling] Ticket found: {channel.name}')
                                                self.last_checked_messages[channel_key] = msg.id
                                                await self.auto_claim_ticket(msg)
                            except discord.Forbidden:
                                pass  # No permission yet
                            except Exception as e:
                                pass  # Ignores other errors
                    
                    # Checks threads
                    for thread in guild.threads:
                        thread_name = thread.name.lower()
                        if any(ticket_name in thread_name for ticket_name in self.ticket_channel_names):
                            try:
                                messages = [msg async for msg in thread.history(limit=1)]
                                if messages:
                                    msg = messages[0]
                                    if msg.components:
                                        age = (discord.utils.utcnow() - msg.created_at).total_seconds()
                                        if age < 120:
                                            thread_key = f"{guild.id}_thread_{thread.id}"
                                            if self.last_checked_messages.get(thread_key) != msg.id:
                                                print(f'🔍 [Polling] Ticket thread found: {thread.name}')
                                                self.last_checked_messages[thread_key] = msg.id
                                                await self.auto_claim_ticket(msg)
                            except discord.Forbidden:
                                pass
                            except Exception as e:
                                pass
                
            except Exception as e:
                print(f"❌ Polling error: {e}")
            
            await asyncio.sleep(self.polling_interval)
    
    
    async def auto_claim_ticket(self, message: discord.Message) -> None:
        """Detects and clicks the claim button automatically"""
        try:
            # 🔒 Checks server whitelist
            if self.allowed_guilds:  # If the list is not empty
                if not message.guild or message.guild.id not in self.allowed_guilds:
                    return  # Ignores disallowed servers
            
            # Checks whether this is a ticket channel
            if not self.is_ticket_channel(message.channel):
                return
            
            # Checks whether the message has components
            if not message.components:
                return
            
            print(f'🎫 Ticket detected in: {message.channel.name}')
            print(f'⏳ Waiting {self.claim_delay}s...')
            
            await asyncio.sleep(self.claim_delay)
            
            # Searches for the claim button
            for action_row in message.components:
                for component in action_row.children:
                    # Checks the label
                    if hasattr(component, 'label') and component.label:
                        if 'claim' in component.label.lower():
                            print(f'🎯 Button found: {component.label}')
                            
                            # Attempts to click using the custom_id
                            if hasattr(component, 'custom_id'):
                                success = await self.click_button(message, component.custom_id)
                                if success:
                                    print(f'✅ Claim completed successfully!')
                                    return
                    
                    # Checks custom_id only
                    if hasattr(component, 'custom_id') and component.custom_id:
                        if 'claim' in component.custom_id.lower():
                            print(f'🎯 Button found (custom_id): {component.custom_id}')
                            success = await self.click_button(message, component.custom_id)
                            if success:
                                print(f'✅ Claim completed!')
                                return
            
            print('⚠️ Claim button not found')
                            
        except Exception as e:
            print(f'❌ Auto-claim error: {e}')
    
    async def on_guild_channel_create(self, channel: Any) -> None:
        """Detects when a new channel is created, usually a new ticket"""
        try:
            if not self.auto_claim_enabled:
                return
            
            # 🔒 Checks server whitelist
            if self.allowed_guilds:
                if not channel.guild or channel.guild.id not in self.allowed_guilds:
                    return
            
            # Checks whether this is a ticket channel
            if not self.is_ticket_channel(channel):
                return
            
            print(f'🆕 New ticket channel created: {channel.name}')
            
            # Waits briefly for the initial message to be sent
            await asyncio.sleep(2)
            
            # Fetches messages and attempts to claim
            await self.fetch_and_claim_message(channel)
            
        except Exception as e:
            print(f'❌ Error while processing new channel: {e}')
    
    async def on_thread_create(self, thread: discord.Thread) -> None:
        """Detects when a new thread is created, usually a ticket thread"""
        try:
            if not self.auto_claim_enabled:
                return
            
            # 🔒 Checks server whitelist
            if self.allowed_guilds:
                if not thread.guild or thread.guild.id not in self.allowed_guilds:
                    return
            
            # Checks whether this is a ticket thread
            thread_name = thread.name.lower()
            if any(ticket_name in thread_name for ticket_name in self.ticket_channel_names):
                print(f'🆕 New ticket thread created: {thread.name}')
                
                # Waits briefly for the initial message to be sent
                await asyncio.sleep(2)
                
                # Fetches messages and attempts to claim
                await self.fetch_and_claim_message(thread)
        
        except Exception as e:
            print(f'❌ Error while processing new thread: {e}')
    
    async def on_thread_update(self, before: discord.Thread, after: discord.Thread) -> None:
        """Detects when the user gains access to a ticket thread"""
        try:
            if not self.auto_claim_enabled:
                return
            
            # 🔒 Checks server whitelist
            if self.allowed_guilds:
                if not after.guild or after.guild.id not in self.allowed_guilds:
                    return
            
            # Checks whether the user was added to the thread
            if self.user not in before.members and self.user in after.members:
                # Checks whether this is a ticket thread
                thread_name = after.name.lower()
                if any(ticket_name in thread_name for ticket_name in self.ticket_channel_names):
                    print(f'👤 You were added to the thread: {after.name}')
                    
                    await asyncio.sleep(2)
                    await self.fetch_and_claim_message(after)
        
        except Exception as e:
            print(f'❌ Error while processing thread update: {e}')
    
    async def on_guild_channel_update(self, before: Any, after: Any) -> None:
        """Detects when the user gains access to a channel after permission changes"""
        try:
            if not self.auto_claim_enabled:
                return
            
            # 🔒 Checks server whitelist
            if self.allowed_guilds:
                if not after.guild or after.guild.id not in self.allowed_guilds:
                    return
            
            # Checks whether this is a ticket channel
            if not self.is_ticket_channel(after):
                return
            
            # Checks whether the user permissions changed
            before_perms = before.permissions_for(after.guild.get_member(self.user.id))
            after_perms = after.permissions_for(after.guild.get_member(self.user.id))
            
            # If the user gained permission to view the channel or send messages
            if (not before_perms.view_channel and after_perms.view_channel) or \
               (not before_perms.send_messages and after_perms.send_messages):
                print(f'🔓 You gained access to the channel: {after.name}')
                
                # Waits briefly
                await asyncio.sleep(2)
                
                # Fetches messages and attempts to claim
                await self.fetch_and_claim_message(after)
        
        except Exception as e:
            print(f'❌ Error while processing channel update: {e}')
    
    async def on_message(self, message: discord.Message) -> None:
        # Flag to avoid duplicate processing
        already_processed = False
        
        # Ignores own messages
        if message.author.id == self.user.id:
            content = message.content.lower()
            
            if content == '!ping':
                latency = round(self.latency * 1000)
                await message.edit(content=f'🏓 Pong! Latency: {latency}ms')
            
            elif content.startswith('!clear'):
                try:
                    parts = content.split()
                    amount = int(parts[1]) if len(parts) > 1 else 10
                    await message.delete()
                    
                    deleted = 0
                    async for msg in message.channel.history(limit=100):
                        if msg.author.id == self.user.id and deleted < amount:
                            await msg.delete()
                            deleted += 1
                            await asyncio.sleep(0.5)
                    
                    print(f"🗑️ {deleted} messages deleted")
                except Exception as e:
                    print(f"❌ Error: {e}")
            
            elif content == '!toggleclaim':
                self.auto_claim_enabled = not self.auto_claim_enabled
                status = "Enabled" if self.auto_claim_enabled else "Disabled"
                await message.edit(content=f'🎫 Auto-claim: {status}')
            
            elif content == '!forceclaim':
                # Manual command to force a claim in the current channel
                if self.is_ticket_channel(message.channel):
                    await message.delete()
                    print(f'🔧 Forcing manual claim in: {message.channel.name}')
                    await self.fetch_and_claim_message(message.channel)
                else:
                    await message.edit(content='⚠️ This is not a ticket channel')
            
            elif content == '!listservers':
                # List all servers with IDs
                servers_list = '\n'.join([
                    f"{'✅' if not self.allowed_guilds or g.id in self.allowed_guilds else '❌'} {g.name} - `{g.id}`"
                    for g in self.guilds
                ])
                info = f"**📋 Your Servers:**\n{servers_list}\n\n{'🌐 Auto-claim active on ALL servers' if not self.allowed_guilds else f'🔒 Whitelist: {len(self.allowed_guilds)} server(s)'}"
                await message.edit(content=info)
            
            elif content.startswith('!addserver'):
                # Add a server to the whitelist
                try:
                    parts = content.split()
                    if len(parts) > 1:
                        guild_id = int(parts[1])
                        if guild_id not in self.allowed_guilds:
                            self.allowed_guilds.append(guild_id)
                            guild = self.get_guild(guild_id)
                            guild_name = guild.name if guild else "Unknown"
                            await message.edit(content=f'✅ Server added: {guild_name} (`{guild_id}`)')
                        else:
                            await message.edit(content=f'⚠️ Server is already in the whitelist')
                    else:
                        await message.edit(content=f'❌ Usage: !addserver <server_id>')
                except ValueError:
                    await message.edit(content=f'❌ Invalid ID')
            
            elif content.startswith('!removeserver'):
                # Remove a server from the whitelist
                try:
                    parts = content.split()
                    if len(parts) > 1:
                        guild_id = int(parts[1])
                        if guild_id in self.allowed_guilds:
                            self.allowed_guilds.remove(guild_id)
                            await message.edit(content=f'✅ Server removed (`{guild_id}`)')
                        else:
                            await message.edit(content=f'⚠️ Server is not in the whitelist')
                    else:
                        await message.edit(content=f'❌ Usage: !removeserver <server_id>')
                except ValueError:
                    await message.edit(content=f'❌ Invalid ID')
            
            elif content == '!clearservers':
                # Clears the whitelist, enabling auto-claim on all servers
                self.allowed_guilds.clear()
                await message.edit(content=f'✅ Whitelist cleared - Auto-claim active on ALL servers')
            
            elif content == '!toggleproxy':
                # Enable or disable proxies
                self.proxies_enabled = not self.proxies_enabled
                status = "Enabled" if self.proxies_enabled else "Disabled"
                await message.edit(content=f'🌐 Proxies: {status}')
            
            elif content == '!listproxies':
                # List configured proxies
                if not self.proxy_list:
                    await message.edit(content='⚠️ No proxies configured')
                else:
                    proxies_info = '\n'.join([
                        f"{i+1}. {p.split('@')[-1] if '@' in p else p}" 
                        for i, p in enumerate(self.proxy_list)
                    ])
                    info = f"**📡 Proxies ({len(self.proxy_list)}):**\n{proxies_info}\n\n🔄 Rotation: {'Enabled' if self.proxy_rotation else 'Disabled'}\n📍 Current proxy: {self.current_proxy_index + 1}"
                    await message.edit(content=info)
            
            elif content.startswith('!addproxy'):
                # Add proxy to the list
                try:
                    parts = content.split(' ', 1)
                    if len(parts) > 1:
                        proxy_url = parts[1].strip()
                        # Basic validation
                        if proxy_url.startswith(('http://', 'https://', 'socks5://', 'socks4://')):
                            self.proxy_list.append(proxy_url)
                            await message.edit(content=f'✅ Proxy added: {proxy_url.split("@")[-1] if "@" in proxy_url else proxy_url}')
                        else:
                            await message.edit(content='❌ Invalid format. Use: http://host:port or http://user:password@host:port')
                    else:
                        await message.edit(content='❌ Usage: !addproxy <proxy_url>')
                except Exception as e:
                    await message.edit(content=f'❌ Error: {e}')
            
            elif content.startswith('!testproxy'):
                # Tests a specific proxy or all proxies
                try:
                    parts = content.split()
                    if len(parts) > 1:
                        # Tests a specific proxy by index
                        index = int(parts[1]) - 1
                        if 0 <= index < len(self.proxy_list):
                            proxy = self.proxy_list[index]
                            await message.edit(content=f'🔄 Testing proxy {index+1}...')
                            result = await self.test_proxy(proxy)
                            status = '✅ Working' if result else '❌ Failed'
                            await message.edit(content=f'Proxy {index+1}: {status}')
                        else:
                            await message.edit(content='❌ Invalid index')
                    else:
                        # Tests all proxies
                        if not self.proxy_list:
                            await message.edit(content='⚠️ No proxy to test')
                            return
                        
                        await message.edit(content=f'🔄 Testing {len(self.proxy_list)} proxies...')
                        results = []
                        for i, proxy in enumerate(self.proxy_list):
                            result = await self.test_proxy(proxy)
                            status = '✅' if result else '❌'
                            results.append(f"{status} Proxy {i+1}")
                        
                        await message.edit(content='\n'.join(results))
                except ValueError:
                    await message.edit(content='❌ Invalid index')
            
            elif content.startswith('!removeproxy'):
                # Remove proxy by index
                try:
                    parts = content.split()
                    if len(parts) > 1:
                        index = int(parts[1]) - 1
                        if 0 <= index < len(self.proxy_list):
                            removed = self.proxy_list.pop(index)
                            await message.edit(content=f'✅ Proxy removed: {removed.split("@")[-1] if "@" in removed else removed}')
                        else:
                            await message.edit(content='❌ Invalid index')
                    else:
                        await message.edit(content='❌ Usage: !removeproxy <index>')
                except ValueError:
                    await message.edit(content='❌ Invalid index')
            
            elif content == '!togglerotation':
                # Enable or disable proxy rotation
                self.proxy_rotation = not self.proxy_rotation
                status = "Enabled" if self.proxy_rotation else "Disabled"
                await message.edit(content=f'🔄 Proxy rotation: {status}')
            
            elif content.startswith('!setdelay'):
                # Configures the claim delay
                try:
                    parts = content.split()
                    if len(parts) > 1:
                        delay = float(parts[1])
                        if 0 <= delay <= 30:
                            self.claim_delay = delay
                            await message.edit(content=f'✅ Delay configured: {delay}s')
                        else:
                            await message.edit(content='❌ Delay must be between 0 and 30 seconds')
                    else:
                        await message.edit(content=f'❌ Usage: !setdelay <seconds>\nCurrent delay: {self.claim_delay}s')
                except ValueError:
                    await message.edit(content='❌ Invalid value')
            
            elif content == '!togglepolling':
                # Enable or disable polling system
                self.polling_enabled = not self.polling_enabled
                status = "Enabled" if self.polling_enabled else "Disabled"
                
                if self.polling_enabled and not hasattr(self, '_polling_task'):
                    self._polling_task = self.loop.create_task(self.polling_tickets())
                
                await message.edit(content=f'🔄 Polling: {status}')
            
            elif content.startswith('!setpolling'):
                # Configures the polling interval
                try:
                    parts = content.split()
                    if len(parts) > 1:
                        interval = int(parts[1])
                        if 5 <= interval <= 60:
                            self.polling_interval = interval
                            await message.edit(content=f'✅ Polling interval: {interval}s')
                        else:
                            await message.edit(content='❌ Interval must be between 5 and 60 seconds')
                    else:
                        await message.edit(content=f'❌ Usage: !setpolling <seconds>\nCurrent interval: {self.polling_interval}s')
                except ValueError:
                    await message.edit(content='❌ Invalid value')
            
            elif content == '!debugticket':
                # Shows current channel debug information
                info = f"""**🔍 Channel Debug:**
Name: `{message.channel.name}`
Type: `{type(message.channel).__name__}`
ID: `{message.channel.id}`
Is ticket? `{self.is_ticket_channel(message.channel)}`
Server: `{message.guild.name if message.guild else 'DM'}`"""
                
                # Checks whether this is a thread
                if isinstance(message.channel, discord.Thread):
                    info += f"\n\n**Thread Info:**"
                    info += f"\nParent: `{message.channel.parent.name if message.channel.parent else 'None'}`"
                    info += f"\nArchived: `{message.channel.archived}`"
                
                await message.edit(content=info)
            
            elif content == '!help':
                help_text = """**🤖 Available Commands:**

**Auto-Claim:**
`!toggleclaim` - Enable/disable auto-claim
`!forceclaim` - Force a manual claim in the current channel
`!setdelay <seconds>` - Set the claim delay (0-30s)
`!togglepolling` - Enable/disable polling (periodic verification)
`!setpolling <seconds>` - Set the polling interval (5-60s)

**Servers:**
`!listservers` - List all servers
`!addserver <ID>` - Add a server to the whitelist
`!removeserver <ID>` - Remove a server from the whitelist
`!clearservers` - Clear whitelist (all servers)

**Proxies:**
`!toggleproxy` - Enable or disable proxies
`!listproxies` - List configured proxies
`!addproxy <url>` - Add proxy
`!removeproxy <index>` - Remove proxy
`!testproxy [index]` - Test proxy/proxies
`!togglerotation` - Enable/disable rotation

**Debug:**
`!debugticket` - Show current channel info
`!ping` - Show latency
`!clear [amount]` - Delete your messages
`!help` - Show this help"""
                await message.edit(content=help_text)
            
            return
        
        # 🔥 AUTO-CLAIM CALL
        if self.auto_claim_enabled:
            await self.auto_claim_ticket(message)
        
        # Automatic DM response
        if isinstance(message.channel, discord.DMChannel):
            await asyncio.sleep(random.uniform(1, 3))
            async with message.channel.typing():
                await asyncio.sleep(random.uniform(1, 2))
                await message.channel.send("Hello. This is an automated response.")
        
        # Reacts to mentions
        if self.user.mentioned_in(message):
            await asyncio.sleep(random.uniform(0.5, 2))
            await message.add_reaction('👋')

async def main() -> None:
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        raise RuntimeError('Missing DISCORD_TOKEN environment variable.')

    client = TicketAutoClaimer()
    
    try:
        await client.start(token)
    except discord.LoginFailure:
        print("❌ Invalid token!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(main())