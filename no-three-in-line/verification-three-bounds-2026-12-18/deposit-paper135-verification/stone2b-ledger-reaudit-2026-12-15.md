# Stone 2b ledger re-audit — strip-dependent entries under the quadratic clock

Date: 2026-12-15. Supersedes §0 and the strip-dependent parts of §§1, 4, 5
of `stone2b-pillar2-ledger-2026-12-14.md`, which assumed a linear clock
$t=(x+y)/2$. The paper defines (eq:clock, `stone2b/paper.tex` line 73,
commit `53b516c`)

$$t(x,y)=-(1-x)^2-(1-y)^2,$$

and states (line 75) that its restriction $g$ to any unit-speed line
satisfies $g''(s)=-2$ identically, so a time slice of width $a$ meets
any line in total length at most $2\sqrt a$. Each entry below quotes
the governing text with its restrictions before judgment. Numerical
checks: `stone2b/checks_quadratic_clock.py` (results
`checks-quadratic-clock-results.json`), superseding the strip parts of
`checks.py`/`checks2.py` (kept on disk, marked superseded).

## 0. The strip bound — verified as written

Governing text (line 221): "along any unit-speed line the quadratic
clock $t$ takes the form $g(s)=g_{\max}-(s-s_0)^2$. Whenever the
preimage of a closed interval $[c-a,c+a]$ under $g$ is nonempty, the
squared distance $(s-s_0)^2$ ranges over a subinterval
$[b,b']\subseteq[0,\infty)$ of length at most $2a$, so the preimage
consists of at most two intervals of combined length
$2(\sqrt{b'}-\sqrt b)\le 2\sqrt{2a}$. In particular, any time interval
of width $a$ meets any line in a set of total length at most
$2\sqrt a$."

Re-derivation: for unit direction $d$,
$t(p_0+sd)=-s^2+Bs+C$ with $B=2[(1-x_0)d_x+(1-y_0)d_y]$, so
$g(s)=g_{\max}-(s-s_0)^2$ with $s_0=B/2$. The preimage of an interval
of width $a$ is $\{s:(s-s_0)^2\in[u,u+a]\}$ for some $u\ge0$ (or a
subinterval thereof), of total length $2(\sqrt{u+a}-\sqrt u)\le
2\sqrt a$, with equality in the tangent case $u=0$. Clipping to the
chord inside $Q$ only shortens it. **The bound is true as stated, and
sharp.**

Numerical (check A): 20,000 random lines/slabs, analytic quadratic-root
measure, chord-clipped: 0 violations, worst ratio $L/(2\sqrt a)=0.994$.
Tangent case (line $x+y=1$, $t\in[-0.51,-0.50]$): length exactly
$0.2=2\sqrt{0.01}$.

## 1. Smoothing slab (lem:smooth, lines 221–225) — verified as written

Governing text: "Since $\|\nabla t\|_2\le2\sqrt2$ on $Q$, translating
from $p$ to $p-u$ and from $w+u$ to $w$ changes $t$ by at most
$\sqrt2\sigma$ each; consequently, the condition $t(w+u)<t(p)$ implies
that either $t(w)<t(p-u)$ or $|t(w)-t(p-u)|\le2\sqrt2\sigma$. By the
strip estimate above, the exceptional time slab of width
$4\sqrt2\sigma$ intersects any line through $p-u$ in length at most
$2\sqrt{4\sqrt2\sigma}<5\sqrt\sigma$."

Restrictions in force: $p\in[\sigma/2,1-\sigma/2]^2$, $u\in\operatorname{supp}\psi$
so $|u|\le\sigma/2$, $\rho_0(w)>0$ only for $w\in[2\sigma,1-2\sigma]^2$
(hence $w,w+u\in Q$), $\sigma\le1/20$ for the kernel coefficient.

Re-derivation: $\nabla t=(-2(1-x),-2(1-y))$, so
$\|\nabla t\|_2\le2\sqrt2$ on $Q$ and each translation changes $t$ by
at most $2\sqrt2\cdot\sigma/2=\sqrt2\sigma$. If $t(w+u)<t(p)$ and
$t(w)\ge t(p-u)$ then
$t(w)-t(p-u)\le[t(w+u)+\sqrt2\sigma]-[t(p)-\sqrt2\sigma]<2\sqrt2\sigma$,
so the exceptional set lies in a slab of width $4\sqrt2\sigma$. Strip
bound: length $\le2\sqrt{4\sqrt2\sigma}=4.757\sqrt\sigma<5\sqrt\sigma$
(numerical ratio 0.951, check B). The earlier chord integral
$A(\theta;p)$ is arclength-based with integrand $\le B$, so the
per-angle error is $\le5B\sqrt\sigma$; the $\psi$-average is $\le\sqrt2 B$
(chord $\le\sqrt2$). Squaring and integrating:
$\frac3\pi(10\sqrt2B^2\sqrt\sigma+25B^2\sigma)\le40B^2\sqrt\sigma$ for
$\sigma\le1/20$ (coefficient maximum 18.84, check B). Jensen and
$\rho_0\le\rho$ give $K[\varrho](p)\le1-\eta+40B^2\sqrt\sigma$; the
$\sigma$ choices give $8B\sigma\le\varepsilon/4$ and
$40B^2\sqrt\sigma\le\eta/2$ exactly as written. The ledger's former
"zero slab error by $t$-linearity" is withdrawn; the paper's
$5B\sqrt\sigma$ error term is correct and needed.

**Verdict: verified as written.**

## 2. Hazard $V_M$ (lem:hazard, lines 361–365) — verified as written

Governing text: "replacing the step truncation
$\varrho_{\le\alpha}$ by the smooth time-restricted density
$\varrho\mathbf 1_{\{t<t(p_\alpha)\}}$ changes the integral by at most
$V_M=C_0(L_\rho/M+B/\sqrt M)$ for an absolute constant $C_0$: indeed,
$\varrho_\gamma$ approximates $\varrho$ uniformly to within
$O(L_\rho/M)$, while discrepancies in the time indicator (including
ties) occur only inside a time slab of width $O(M^{-1})$ since
$|t-t(p_\gamma)|\le2/M$ on $Q_\gamma$, and the strip bound of
lem:smooth contributes $O(B/\sqrt M)$."

Restrictions in force: $A_\alpha(p,z)$ is a dominant-coordinate
integral (measure $\|e\|_\infty\,ds\le ds$), $A_\alpha\le B$; cells
ordered by centre clock $t(p_\gamma)$; far cells only (beyond shell
$R_M$), though the $V_M$ estimate itself is pointwise in $(p,z)$.

Re-derivation: (i) density part: $|\varrho_\gamma-\varrho|\le
L_\rho\cdot\operatorname{diam}Q_\gamma=\sqrt2L_\rho/M$ on $Q_\gamma$;
dominant-coordinate chord $\le1$, contribution $O(L_\rho/M)$.
(ii) indicator part: for $w\in Q_\gamma$ the step indicator
($t(p_\gamma)\le t(p_\alpha)$) and smooth indicator ($t(w)<t(p_\alpha)$)
differ only if $t(w)$ and $t(p_\gamma)$ lie on opposite sides of
$t(p_\alpha)$, hence $|t(w)-t(p_\alpha)|\le|t(w)-t(p_\gamma)|\le2/M$
(componentwise: $|\partial t|\le2$, centre-to-corner $\le1/(2M)$ per
coordinate). The discrepancy set lies in a slab of width $4/M$; strip
bound gives arclength $\le2\sqrt{4/M}=4/\sqrt M$; dominant-coordinate
measure $\le$ arclength; integrand $\le B$; contribution
$\le4B/\sqrt M$. Total $\le\sqrt2L_\rho/M+4B/\sqrt M\le
C_0(L_\rho/M+B/\sqrt M)$ with $C_0=4$. The pointwise $V_M$ bound the
old ledger declared false is correct under the quadratic clock; the
former near-diagonal failure was an artifact of the linear-clock test
model.

Numerical (check C, model smooth density, $B=3$, $L_\rho\le16.7$):
max $|A_{\text{step}}-A_{\text{smooth}}|$ over random lines, divided
by the explicit scale $L_\rho/M+4B/\sqrt M$: 0.017, 0.011, 0.004,
0.008 at $M=16,32,64,128$ — bounded well below 1, consistent with
$V_M=O(L_\rho/M+B/\sqrt M)$.

**Verdict: verified as written.**

## 3. Line-perturbation slab (line 365, second strip use) — verified

Governing text: "parametrizing both lines from $z$ by arclength $s$
with $|s|\le\sqrt2$, points at equal $s$ lie within distance
$O(R_M^{-1})$ and both remain inside $Q$ whenever either density is
positive (by the support collar of lem:smooth for large $M$). A second
application of the strip bound, now at width $O(R_M^{-1})$, shows that
the two smooth time-restricted integrals (including the variation of
$\|e\|_\infty$ across chart seams) differ by
$O((L_\rho+B)/R_M+B/\sqrt{R_M})$."

Restrictions in force: far cells beyond shell $R_M=\lceil\sqrt M\rceil$,
so $\|z-p\|_\infty\ge R_M/M$ up to constants; $p\in Q_\beta$ replaced
by centre $p_\beta$, $|p-p_\beta|\le\sqrt2/(2M)$; $\varrho$ supported
in $[3\sigma/2,1-3\sigma/2]^2$ with $\sigma$ fixed before $M$.

Re-derivation: direction difference $\le|p-p_\beta|/\|z-p\|
=O(R_M^{-1})$; equal-arclength points differ by $O(R_M^{-1})$;
$t$-values differ by $\|\nabla t\|\cdot O(R_M^{-1})=O(R_M^{-1})$, so
the time indicators differ only inside a slab of width
$O(R_M^{-1})$; strip bound gives length $O(1/\sqrt{R_M})$, integrand
$\le B$: $O(B/\sqrt{R_M})$. Density values differ by
$L_\rho\cdot O(R_M^{-1})$ over a chord $\le\sqrt2$: $O(L_\rho/R_M)$.
$\|e\|_\infty=\max(|e_x|,|e_y|)$ is Lipschitz in direction (bounded
derivative, seams included), contributing $O(B/R_M)$. Support collar:
displacement $O(R_M^{-1})\to0$ at fixed $\sigma$, so for large $M$
both points are in $Q$ whenever either density is positive, as
written. Total $O((L_\rho+B)/R_M+B/\sqrt{R_M})$ ✓.

Numerical (check D): max integral difference over random far-line
perturbations, divided by $(L_\rho+B)/R_M+B/\sqrt{R_M}$: 0.008,
0.005, 0.006 at $M=64,256,1024$.

**Verdict: verified as written.**

## 4. ODE translation bound (lem:ode, line 424) — verified as written

Governing text: "whenever two parallel short lines differ by a shift
of at most $2\sqrt2/M$ in continuum coordinates, their loads satisfy
$|R_\ell(k)-R_{\ell'}(k)|=O(V_M)+O_M(n^{-1})$… Wherever the processed
regions differ, or where either line meets the active cell, the clock
value $t$ lies within $O(M^{-1})$ of the active cell's centre time
(combining the shift $2\sqrt2/M$ with the variation $2/M$ of $t$
across a cell), so the strip bound of lem:smooth limits that part to
$O(B/\sqrt M)$."

Restrictions in force: $R_\ell(k)$ agrees with the primitive load of
the step density up to $O_M(n^{-1})$ (eq:round); primitive load
$\mu(\ell;\rho)=\|d\|_2^{-1}\int\rho\,ds\le\int\rho\,ds$ since
$\|d\|_2\ge1$; $\varrho$ compactly supported in the interior, so no
boundary term.

Re-derivation: processed-region membership of a point $w$ is decided
by its cell's centre clock against the active centre time $t(p_\alpha)$.
For corresponding points $w,w'$ on the shifted lines, membership can
differ only if $|t(w)-t(p_\alpha)|\le|t(w)-t(p_\gamma)|
+|t(w)-t(w')|+|t(w')-t(p_{\gamma'})|\le2/M+2\sqrt2\cdot(2\sqrt2/M)+2/M
=12/M$: a slab of width $24/M=O(M^{-1})$. Strip bound: length
$O(1/\sqrt M)$; load contribution $\le B\cdot O(1/\sqrt M)=O(B/\sqrt M)$
(the $1/\|d\|_2$ factor only helps). On the common processed region,
cell centres of corresponding points lie within $O(1/M)$, so step
values differ by $O(L_\rho/M)$ and loads by $O(L_\rho/M)$. Total
$O(V_M)+O_M(n^{-1})$ ✓. The old ledger's repaired bound $8B/M$ (via
$|a+b|\ge1$ under the linear clock) is superseded; the paper's
$O(B/\sqrt M)$ is correct as written.

Numerical (check E): parallel-line load differences in a clock-ordered
step model, divided by $L_\rho/M+4B/\sqrt M$: 0.14, 0.09, 0.03 at
$M=32,64,128$, decaying.

**Verdict: verified as written.**

## 5. ODE subinterval increment (line 426) and unmatched slab (line 457) — verified

Governing text: "the contributing cells all lie inside the subinterval
enlarged by $2/M$ on each side… bounds the total increment of $R_\ell$
over the subinterval uniformly in $\ell$ by
$2B\sqrt{a+4/M}+O_M(n^{-1})\le\xi/(64D_0)$, since
$2B\sqrt a=\xi/(128D_0)$ and $M$ and then $n$ are taken sufficiently
large," with $a=(\xi/(256BD_0))^2$. Line 457: "the enlarged time slab
intersects each line in at most two segments of combined length at
most $2\sqrt{a+4/M}$, which cross at most $O(M\sqrt{a+4/M}+1)$ cells."

Re-derivation: enlarged width $\le a+4/M$; strip bound gives length
$\le2\sqrt{a+4/M}$ in at most two segments (preimage structure of §0);
increment $\le B\cdot2\sqrt{a+4/M}$ (again $1/\|d\|_2\le1$).
$2B\sqrt a=\xi/(128D_0)$ exactly. The final inequality
$2B\sqrt{a+4/M}\le\xi/(64D_0)$ is equivalent to $M\ge4/(3a)$; $a$
depends only on $\xi,B,D_0$, all fixed before $M$ in the hierarchy
$\sigma\to\delta\to H_0\to M\to\varepsilon_0\to K_0\to H_1\to n$, so
this is a legitimate largeness condition on $M$ (check E). Cells
crossed: total coordinate variation $\le\sqrt2\cdot$length, cells
$\le M(\text{var}_x+\text{var}_y)+1=O(M\sqrt{a+4/M}+1)$ ✓.

**Verdict: verified as written.**

## 6. Cosmetic points G2, G3 — dispositions stand

**G2** (lem:ode, line 455): the paired weight difference bound
$8D_0\omega(k)/\xi$ uses $|d\log p_{\le1}/dF|\le4/\xi$, valid while
$p_{\le1}\ge\xi/4$, i.e. $F\le2-\xi/2$ on the relevant lines. The paper
does not state the bootstrap explicitly. It closes from the
already-established $\max_k\Delta(k)=O_{B,H_0,\xi}(V_M)+O_M(n^{-1})$
(line 453) and the translation estimate: $\omega(k)\le2\Delta(k)
+O(V_M)$, which is $<\xi/(16D_0)$ for large $M$ since $V_M\to0$ under
the paper's own $V_M=C_0(L_\rho/M+B/\sqrt M)$. Clock-independent;
disposition unchanged: cosmetic.

**G3** (population concentration, medium test lines, lines 800–805):
censoring adds $c/(1-\nu)$ rather than $c$; the difference
$c\nu/(1-\nu)=O(\log n/n^2)$ is absorbed by the margin
$u_\ell-c\ge M/(nH_1)$ in the entrywise inequality
$((1+c)I+\mathcal Q_C)/(1+u_\ell)\le I+\mathcal Q_C$. Clock-independent;
disposition unchanged: cosmetic.

## 7. What changes in the ledger

- §0 (G1): **withdrawn in full.** The strip bound and pointwise $V_M$
  are correct as written under the quadratic clock. The four
  "repairs" are superseded by §§1–5 above.
- §1 (smoothing): verdict unchanged ("verified"), basis corrected:
  the slab error is the paper's $5B\sqrt\sigma$, not zero.
- §4 (hazard): "verified modulo G1 repair" → **verified as written**.
- §5 (ODE): translation and subinterval entries verified as written;
  G2 cosmetic stands.
- All other ledger entries (§§2, 3, 6–16) did not use the strip bound
  or the clock shape and are unaffected.

Combined with stone 2 (Pillar 1): **the lifting proof re-derives in
full with no incorrect estimate found; two cosmetic exposition points
(G2, G3) closable from material already in the proof. The theorem
$\liminf f(n)/n\ge1.53002475$ is independently established.**
