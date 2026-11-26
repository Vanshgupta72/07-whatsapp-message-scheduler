import pywhatkit

mob = input("Enter the mobile np: ")
h = int(input("Enter the hour is 24 hour format: "))
m = int(input("Enter the minute: "))
ans = "+91" + mob

pywhatkit.sendwhatmsg(ans, "This is sended through AI: ", h,m)
