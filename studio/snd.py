import numpy as np,wave
r=44100;n=30*r;t=np.arange(n)/r;o=np.zeros(n);g=np.random.default_rng(1)
def add(a,s,x):
  i=int(a*r);m=min(len(x),n-i);o[i:i+m]+=s*x[:m]
def tone(f,d,k):
  u=np.arange(int(d*r))/r;return (np.sin(2*np.pi*f*u)+.25*np.sin(4*np.pi*f*u))*np.exp(-k*u)*np.minimum(1,u*200)
ch=[(57,60,64,69),(53,57,60,65),(48,55,60,64),(55,59,62,67)];h=lambda m:440*2**((m-69)/12)
for b in range(60):
  c=ch[b//8%4];a=b*.5
  add(a,.10,tone(h(c[[0,2,1,3][b%4]]+12),.9,5))
  if b%2==0:add(a,.16,tone(h(c[0]-12),.9,3.5));u=np.arange(int(.2*r))/r;add(a,.3,np.sin(2*np.pi*(50*u+4*(1-np.exp(-30*u))))*np.exp(-18*u))
  else:add(a,.05,g.normal(size=2500)*np.exp(-np.arange(2500)/500))
for a in(4,11.5,19,25.5):
  u=np.linspace(0,1,int(.35*r));add(a-.2,.10,np.convolve(g.normal(size=len(u)),np.ones(12)/6,'same')*np.sin(np.pi*u)**2)
for a in(7.3,14.8,21.7):add(a,.3,tone(1320,.15,35));add(a+.25,.2,tone(h(84),.6,7))
o*=np.minimum(1,(30-t)/1.2);o*=.8/abs(o).max()
w=wave.open('a.wav','wb');w.setparams((1,2,r,0,'NONE',''));w.writeframes((o*32767).astype('<i2').tobytes())
