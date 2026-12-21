# 307 — Stabilità del nucleo e del bordo

## Esempio riproducibile con campi già presenti

Si scalano le lunghezze con una scala ℓ, i campi con ℓ⁻³ᐟ² e le densità con ℓ⁻⁵. Si sceglie κ₅²/ℓ³=12 come esempio matematico. Il test non stabilisce separazione dal cutoff. Q=(x,y,p,a) comprende due componenti noetiche attive, lo scalare φ indicato con p e lo pseudoscalare a. Termini e coefficienti sono una scelta candidata, non misure. Eventuali altre componenti richiedono un test separato.

$$s=x^2+y^2,\quad U=2s-2.5s^2+s^3+y^2/2+p^2+1.5a^2+s(p^2+a^2)/4.$$

L'anisotropia rompe la simmetria continua nel piano noetico. L'interazione N–X si annulla al fondo insieme alle derivate prime. Al punto (1,0,0,0) il potenziale vale 1/2, L/ℓ=1 e la Hessiana ha autovalori (4,1,2.5,3.5). Tutte le masse quadrate sono positive. La scelta non dimostra né la durata quantistica del falso vuoto né la validità ultravioletta. Una famiglia classica a curvatura inferiore si ottiene riscalando la normalizzazione fisica del potenziale e dei campi, con nuova verifica dei rapporti al cutoff.

## Prova non lineare nel settore omogeneo

Si usa il taglio chiuso di de Sitter 5D con sezioni S⁴ e fattore B. Questa è la dinamica del bulk, distinta dalla brana S³ di 304. Nel seguito t è tempo proprio del bulk in unità ℓ, H=B′/B ed E=|Q′|²/2+U.

$$H^2+B^{-2}=2E,\quad H'=B^{-2}-4|Q'|^2,\quad
Q''+4HQ'+\nabla U=0,\quad E'=-4H|Q'|^2.$$

Il fondo ha B=cosh t. Al collo t=0 si impongono H=0 e B=(2E₀)⁻¹ᐟ². Scegliere s>2/3 e E₀<14/27, altezza della barriera. In tale regione U≥1/2. Durante l'espansione E non cresce, dunque il campo non raggiunge la barriera. Inoltre

$$B''/B=2E-4|Q'|^2\ge 1-8(E_0-1/2)>23/27.$$

La disuguaglianza avvia l'espansione e ne esclude l'arresto per continuità. Invertendo il parametro di integrazione e le velocità vale lo stesso limite allontanandosi dal collo verso tempi negativi. Questa è una prova di confinamento per dati al collo. Per perturbazioni sufficientemente piccole il minimo isolato garantisce piccole escursioni dei campi. Non segue stabilità per dati arbitrari imposti in un passato remoto in contrazione, dove il termine di attrito cambia segno.

Al livello lineare sul fondo costante, ogni armonica scalare di indice n su S⁴ ha frequenza quadrata $m_i^2+n(n+3)/B^2$. Durante l'espansione l'energia dell'oscillatore decresce per attrito e diluizione del gradiente. Questa conclusione riguarda il fondo esteso senza bordo. I modi della parete, quelli gravitazionali generali e le fluttuazioni quantistiche richiedono altri calcoli.

## Rimbalzo della brana e parete del nucleo

Se la brana del capitolo 304 è interamente immersa nel tratto esattamente de Sitter, $a_{\min}=(b^2+L^{-2})^{-1/2}$ e $a=a_{\min}\cosh(\tau/a_{\min})$ ponendo il minimo a τ=0. Per bL=0,5 il minimo è 0,894427 L. La radice semplice persiste per piccole variazioni lisce della funzione di moto con segni di raccordo invariati. Serve un nucleo abbastanza esteso. Questa non è una prova di stabilità delle deformazioni della brana.

Si testa separatamente un confine di fase sottile di tensione costante positiva, senza identificare la parete con la brana materiale. Interno $f_i=1-h^2R^2$, esterno $f_o=1-\mu/R^2$, λ=κ₅²σ_p/3. Per orientazioni ε fissate vale
$\epsilon_i\sqrt{\dot R^2+f_i}-\epsilon_o\sqrt{\dot R^2+f_o}=\lambda R$.
Elevando al quadrato due volte si ottiene una condizione necessaria

$$\dot R^2=F=-1+A R^2+D/R^2+C/R^6,$$
$$A=(\lambda^2+h^2)^2/(4\lambda^2),\quad D=\mu(\lambda^2-h^2)/(2\lambda^2),\quad C=\mu^2/(4\lambda^2).$$

Per un equilibrio regolare ammesso anche dai segni originali F=F′=0. Eliminando D si ricava $F''=8A+24C/R^8>0$. Poiché $\delta\ddot R=F''\delta R/2$, esiste un modo crescente. **Nessun equilibrio statico radialmente stabile in questa classe**, indipendentemente dai parametri. La tensione è un'approssimazione, non derivata dalla parete spessa. L'esempio numerico h=λ=1, R²=3/4, μ=R³ ha segni (+,−), non il normale esterno crescente. Verifica F″=16, senza dimostrare l'esistenza di un genitore asintoticamente piatto.
