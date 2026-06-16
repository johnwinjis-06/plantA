n=int(input("enter the limit"))
for i in range(2,n+1):
   if i%2!=0:
      print(i)
if n<=1:
    print("no prime no")
elif n==2:
   print("2")   