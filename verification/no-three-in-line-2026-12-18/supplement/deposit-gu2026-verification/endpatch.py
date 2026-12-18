"""Exact rational check of the two-pass parity-class construction for 98a.
Usage: python3 endpatch.py < v96.dat

The input table and the integer replay of the angular integral on the old
region are described in PROOF.md. This program recomputes the short lines,
all pointwise bounds on the new region and the final corollary, and checks
the integer magnitude bounds of the appendix.
"""
import sys
from fractions import Fraction as Q
from math import gcd, comb

N = 96
UNIT = 100000
D = 64
PI_LO = Q(314159265, 10**8)
SCALE = Q(100000073, 10**8)
K0 = 3 / PI_LO**2
AREA = Q(1,196608)
L = Q(1759,10**6)
# Numerical lemma for the old region, in the order of angular96.txt
OLD = [(2560,8422049967282687),(5120,16844099800291015),
       (10240,33688198666096682),(16384,53901104058291237),
       (16384,53901094566748863),(16384,53881984410588252)]
# Each row: left end of the u interval, then 10^6 times the angular bounds at its two ends
ROWS = [(8,997283,996928),(10,997053,997019),(12,997101,997253),
        (14,997310,997586),(16,997628,997989),(18,998020,998448)]

def require(flag):
    if not flag:
        raise ArithmeticError('certificate condition failed')

def arctan_sum(q,n):
    return sum(Q((-1)**i,(2*i+1)*q**(2*i+1)) for i in range(n))

def check_input(data):
    require(data[0]==N and len(data)==1+N*N+(N+1)**2)
    h=[data[1+i*N:1+(i+1)*N] for i in range(N)]
    t=[data[1+N*N+i*(N+1):1+N*N+(i+1)*(N+1)] for i in range(N+1)]
    require(h==[list(r) for r in zip(*h)])
    require(t==[list(r) for r in zip(*t)])
    require(min(map(min,h))>=0 and max(map(max,h))==795012)
    require(sum(map(sum,h))==1445069063 and h[90][90]==28)
    require(all(abs(x)<=3000000 for row in t for x in row))
    changes={}
    for i in range(N):
        for j in range(N):
            if t[i][j]==t[i+1][j+1]:
                require(t[i][j]!=t[i+1][j] and t[i][j]!=t[i][j+1])
            times=(t[i][j],t[i+1][j],t[i][j+1],t[i+1][j+1])
            require(max(times)-min(times)<=150000)
            changes.setdefault(max(times),[]).append((i,j,h[i][j]))
    # The cells that arrive entirely early change only at the largest vertex time of a cell.
    # Update the absolute sum of the mixed differences group by group.
    coeff=[[0]*(N+1) for _ in range(N+1)]
    norm=0
    for time in sorted(changes):
        for i,j,w in changes[time]:
            for x,y,c in ((i,j,-w),(i+1,j+1,-w),(i+1,j,w),(i,j+1,w)):
                norm-=abs(coeff[x][y])
                coeff[x][y]+=c
                norm+=abs(coeff[x][y])
        require(norm<300000000)
    require(2*8*300000000*(2*N*512*16384)
            +2*1445069063*3*512*32767*8 < 2**63)
    return h

def capacity(h):
    # At an integer intercept, split the chord into pieces of principal length 1/|a|
    # and take the height inside each piece.
    def chord(a,b,c):
        w=abs(a)
        start=2*w*c+a
        den=2*w*b
        val=0
        for i in range(w*N):
            j=(start+2*a*i)//den
            if 0<=j<N:
                val+=h[i//w][j]
        return Q(val,w*N*UNIT*b)
    def full(b):
        best=Q(max(map(sum,h)),N*UNIT) if b==1 else Q(0)
        for a in range(-b,b+1):
            if a and gcd(a,b)==1:
                best=max(best,max(chord(a,b,c) for c in
                         range(-N*max(a,0),N*(b-min(a,0))+1)))
        return best
    require(full(1)==Q(2398399,1200000))
    require(all(full(b)<Q(8,5) for b in (2,3,4)))
    require(Q(max(map(max,h)),5*UNIT)<Q(8,5))
    require(sum(h[90])==14513974)
    near=[chord(1,1,c) for c in (-1,0,1)]+[chord(-1,1,c) for c in (181,182)]
    require(max(near)==Q(9470731,N*UNIT))
    require(max(near+[Q(sum(h[90]),N*UNIT)])<Q(8,5))
    require(SCALE*Q(2398399,1200000)<2)
    require(SCALE*Q(8,5)+Q(12,5)*Q(20,D*N)<2)

def corners(h):
    g = [[0]*(N+1) for _ in range(N+1)]
    for i,row in enumerate(h):
        for j,c in enumerate(row):
            g[i][j] -= c
            g[i+1][j+1] -= c
            g[i+1][j] += c
            g[i][j+1] += c
    return [(i*D,j*D,c) for i,row in enumerate(g)
            for j,c in enumerate(row) if c]

def ceildiv(a,b):
    return -((-a)//b)

def integral(a,b,l,r):
    # Integer upper bound for the integral of (a+b/m)^2 over [l,r]
    p,q=l
    s,t=r
    w=s*q-p*t
    require(w>0)
    ans=ceildiv(a*a*w,q*t)
    if not b:
        return ans
    require(p>0)
    ans+=ceildiv(b*b*w,p*s)
    # z=w/e: odd-power expansion of log(r/l). The remainder is treated according to
    # its sign before multiplication by 2ab.
    e=s*q+p*t
    w2=w*w
    e2=e*e
    num=2*w*(105*e2**3+35*w2*e2**2+21*w2**2*e2+15*w2**3)
    den=105*e**7
    ans+=ceildiv(2*a*b*num,den)
    if a*b>0:
        ans+=ceildiv(4*a*b*w**9,9*e**7*(e2-w2))
    return ans

def chart(corn,vertex,centre):
    X,Y=vertex
    U,V=centre
    a=b=0
    steps={}
    for x,y,c in corn:
        A,B=x-X,Y-y
        u,v=(A,B) if c>0 else (x-U,V-y)
        require(v!=0)
        if v>0:
            a+=A*c
            b+=B*c
        if u*v<0 and abs(v)<abs(u):
            d=gcd(u,v)
            r=(abs(v)//d,abs(u)//d)
            f,g=steps.get(r,(0,0))
            z=c if u>0 else -c
            steps[r]=(f+z*A,g+z*B)
    require(b==0)
    prev=(0,1)
    val=0
    for r in sorted(steps,key=lambda e:Q(*e)):
        val+=integral(a,b,prev,r)
        da,db=steps[r]
        a+=da
        b+=db
        prev=r
    return val+integral(a,b,prev,(1,1))

def vertex_bound(c,v,z):
    total=0
    x,y=v
    X,Y=z
    for flip in (False,True):
        for a,b,p,q in ((x,y,X,Y),(y,x,Y,X)):
            if flip:
                b,q=N*D-b,N*D-q
            total+=chart(c[flip],(a,b),(p,q))
    return Q(total,(N*D*UNIT)**2)

def xy(u,v):
    return (91*D-u-v,91*D-u+v)

def patch(h):
    c=(corners(h),corners([r[::-1] for r in h]))
    require([r[0] for r in ROWS]==list(range(8,20,2)))
    for u,left,right in ROWS:
        bound=[Q(left,10**6),Q(right,10**6)]
        # At each u endpoint take the maximum over the v endpoints, then interpolate by convexity.
        for v in (0,2):
            z=xy(u+1,v+1)
            edge=[max(vertex_bound(c,xy(u+i,v+j),z) for j in (0,2)) for i in (0,2)]
            require(all(K0*e<=b for e,b in zip(edge,bound)))

class Poly:
    """Rational coefficients, stored by increasing degree."""
    def __init__(self,*coeff):
        self.c=tuple(map(Q,coeff))
    def __add__(self,other):
        z=list(self.c)
        if not isinstance(other,Poly):
            other=Poly(other)
        z.extend([Q(0)]*max(0,len(other.c)-len(z)))
        for i,b in enumerate(other.c):
            z[i]+=b
        return Poly(*z)
    __radd__=__add__
    def __neg__(self):
        return Poly(*[-a for a in self.c])
    def __sub__(self,other):
        return self+(-other)
    def __rsub__(self,other):
        return -self+other
    def __mul__(self,other):
        if not isinstance(other,Poly):
            other=Poly(other)
        z=[Q(0)]*(len(self.c)+len(other.c)-1)
        for i,a in enumerate(self.c):
            for j,b in enumerate(other.c):
                z[i+j]+=a*b
        return Poly(*z)
    __rmul__=__mul__
    def __truediv__(self,k):
        return self*Q(1,k)
    def __pow__(self,n):
        p=Poly(1)
        for _ in range(n):
            p=p*self
        return p
    def shift(self,t,sgn):
        # Coefficients of f(t+sgn*r) as a polynomial in r; each coefficient is itself a polynomial
        return [sum(a*comb(i,j)*sgn**j*t**(i-j)
                    for i,a in enumerate(self.c) if i>=j)
                for j in range(len(self.c))]
    def average(self):
        return sum(c/(i+1) for i,c in enumerate(self.c))
    def positive(self):
        n=len(self.c)-1
        for k in range(n+1):
            require(sum(self.c[i]*comb(k,i)/comb(n,i) for i in range(k+1))>0)

def side(f,t):
    return sum(a*b*t**(i+j+1)/((j+1)*(i+j+1))
               for i,a in enumerate(f) for j,b in enumerate(f))

def log_above(r):
    require(r>=1)
    z=(r-1)/(r+1)
    return 2*sum(z**i/i for i in range(1,32,2))+2*z**33/(33*(1-z*z))

def mixed(f,g,m,M,r):
    # f on the long side, g on the short side. The logarithm is multiplied only by the
    # constant term of f and a nonnegative integral over the short side.
    log_term=m*(log_above(r)-1)+M/r
    out=Poly(0)
    for i,a in enumerate(f):
        for j,b in enumerate(g):
            q=m**(i+j+1)*(Q(1,i+1)+Q(1,j+1))/(i+j+1)
            if i:
                q+=m**(j+1)*(M**i-m**i)/(i*(j+1))
            else:
                q+=m**j*log_term/(j+1)
            out+=a*b*q
    return out

def waves():
    a=Poly(Q(12,5),-Q(3,2))
    c=Poly(Q(11,20),Q(7,5),-Q(7,5))
    b=(6*c-a)/5
    for j in range(24):
        t=Poly(Q(j,24),Q(1,24))
        shifted=b.shift(t,1)[0]
        shifted.positive()
        (Q(4,5)-shifted).positive()
        u,left,right=ROWS[5-j//4]
        x=(20-12*t-u)/2
        base=(left+(right-left)*x)/10**6
        d=(1-SCALE**2*base-2*L**2)/(2*L)
        d.positive()
        f=c.shift(t,-1)
        g=a.shift(t,1)
        num=min(2*j+1,47-2*j)
        r=Q(48-num,num)
        h=mixed(g,f,t,1-t,r) if j<12 else mixed(f,g,1-t,t,r)
        (d**2-side(a.shift(t,-1),t)/4).positive()
        (d**2-side(f,t)-side(g,1-t)/36-h/6).positive()
    return (a+3*b).average()/4

def main():
    data=list(map(int,sys.stdin.buffer.read().split()))
    h=check_input(data)
    require(16*arctan_sum(5,8)-4*arctan_sum(239,3)>PI_LO)
    pi_upper=16*arctan_sum(5,9)-4*arctan_sum(239,4)
    require(AREA==Q(2*(20-8)*8,(D*N)**2))
    require(2*K0*AREA<L**2)
    vmax=max(Q(v,n*10**12) for n,v in OLD)
    require(vmax==Q(8422049967282687,2560*10**12))
    require(3*vmax*Q(100000074,10**8)**2>pi_upper**2)
    old=SCALE**2*K0*vmax
    require(old<1-Q(1,10**8))
    capacity(h)
    patch(h)
    mean=waves()
    require(mean==Q(87,100))
    mass=SCALE*(Q(sum(map(sum,h)),N*N*UNIT)-AREA*Q(h[90][90],UNIT))+AREA*mean
    require(mass==Q(2312118711540664051,1474560000000000000))
    require(mass>Q(15680058536,10**10)>Q(963379857023021,614400000000000))
    print('bound from the six maxima of the old certificate',old)
    print('strict bounds for both passes in P hold; average height',mean)
    print('total mass',mass)

if __name__=='__main__':
    main()
