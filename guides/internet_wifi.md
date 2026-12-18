INTERNET / WI-FI (Windows laptop or PC):
1. Check Wi-Fi is on, airplane mode is off, and the cable is plugged in. Try another website and another device on the same network.
2. Restart the laptop/PC.
3. Open Command Prompt and run: ipconfig /all (check that an IP address is assigned; 169.254.x.x means no DHCP).
4. Run: ipconfig /release then ipconfig /renew
5. Run: ipconfig /flushdns
6. Run: ping 8.8.8.8 (tests internet) and then ping the default gateway shown in ipconfig (tests local network).
7. Run: nslookup google.com (tests DNS). If ping 8.8.8.8 works but websites do not, it is a DNS problem.
8. Forget and re-join the Wi-Fi network; check whether the VPN is on and try turning it off.
9. If still failing: ask IT to check the network port or access point, the DHCP scope or VLAN, and the adapter driver.
