# 310 — Flussi opposti presso una superficie marginale

Si verifica il settore locale del nucleo con una seconda implementazione. In $ds^2=-e^{2s}du\,dv+r^2d\Omega_3^2$ si integrano

$$r_{uv}=-2(r_ur_v+e^{2s}/4)/r+2Ure^{2s},$$
$$s_{uv}=-3r_{uv}/(2r)-6x_ux_v+2Ue^{2s},$$
$$x_{uv}=-3(r_ux_v+r_vx_u)/(2r)-e^{2s}U_x/4.$$

Per i=u,v il vincolo è $r_{ii}-2s_ir_i+4rx_i^2=0$. La massa è $m=r^2(1+4e^{-2s}r_ur_v)$. Sul rettangolo [−0,65;−0,25] × [−0,2;0,2] il controllo esatto è $r=(1+uv)/(1-uv)$, $e^s=2/(1-uv)$, x=1, m=r⁴. Su ciascun lato iniziale si mantiene r e si aggiunge a x un impulso ε sin⁴(πz), z frazione di lato. Si integra il vincolo per correggere s. Il metodo usa rettangoli centrati e cinque iterazioni di punto fisso. I vincoli sono misurati escludendo due strati di bordo.

| ε | Massimo residuo 64 | 128 | 256 | max abs(m−r⁴) a 256 | v di rᵤ=0 al bordo finale |
|---|---:|---:|---:|---:|---:|
| 0 | 1,33e−4 | 3,52e−5 | 9,06e−6 | 3,45e−6 | 8,11e−8 |
| 0,003 | 2,01e−4 | 5,22e−5 | 1,32e−5 | 0,000906 | 0,000496 |
| 0,010 | 2,51e−3 | 6,54e−4 | 1,65e−4 | 0,010147 | 0,005632 |

Il residuo decresce circa di un fattore quattro al raddoppio. Lo scarto rispetto a de Sitter a ε positivo include risposta fisica. Lo spostamento in v dipende dalla parametrizzazione. Questo dominio locale non contiene il raccordo completo all'esterno di 309. Non misura l'evoluzione tardiva di un orizzonte di Cauchy. Per discriminare la mass inflation serve seguire gli stessi dati di collasso con flussi entranti e uscenti fino a grandi blueshift, verificando convergenza di massa e invarianti lungo raggi identificati geometricamente. Vedi [Carballo-Rubio e collaboratori](https://arxiv.org/abs/2402.14913).
