"""Rende una pagina di un PDF come immagine png. Uso: pag.py file.pdf N uscita.png [dpi] [x0,y0,x1,y1 in frazioni]"""
import sys,pymupdf
pymupdf.TOOLS.mupdf_display_errors(False)
d=pymupdf.open(sys.argv[1]); p=d[int(sys.argv[2])-1]; r=p.rect
dpi=int(sys.argv[4]) if len(sys.argv)>4 else 130
c=None
if len(sys.argv)>5:
    a=[float(x) for x in sys.argv[5].split(',')]; c=pymupdf.Rect(r.x0+a[0]*r.width,r.y0+a[1]*r.height,r.x0+a[2]*r.width,r.y0+a[3]*r.height)
z=dpi/72
w=(c or r).width*z
if w>1900: z*=1900/w
x=p.get_pixmap(matrix=pymupdf.Matrix(z,z),clip=c,colorspace=pymupdf.csGRAY); x.save(sys.argv[3]); print(x.width,x.height,len(d))
