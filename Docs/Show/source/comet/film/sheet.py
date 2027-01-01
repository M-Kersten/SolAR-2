import sys; from PIL import Image
# sheet.py name count columns width height
n,c,k,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); p="/private/tmp/claude-502/s/858970565733/scratchpad/film/out/"; W=Image.new("RGB",(k*w,-(-c//k)*h))
for i in range(c): W.paste(Image.open(p+n+"_%05d.jpg"%i).resize((w,h),3),(i%k*w,i//k*h))
W.save(p+n+"_sheet.jpg",quality=92)
