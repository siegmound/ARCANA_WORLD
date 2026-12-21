# 337 — Transizione dei campi e bilancio energetico

## Controllo della fase

Con ψ=x+iy si calcola w=(1/2π)Σ arg(ψ_{j+1}/ψ_j) intorno a u. Sul primo anello del controllo temporale si contano anche le intersezioni orientate del poligono con il semiasse reale positivo. I due conteggi concordano a tutti i campioni. All'istante in cui ψ si annulla il numero di avvolgimenti non è definito.

| c | N | ε | τ dello zero centrale stimato | ultimo τ accettato |
|---|---:|---:|---:|---:|
| 0 | 192 | 0,35 | assente | 0,949 |
| 7,6 | 192 | 0,35 | 0,44712 | 0,478 |
| 8 | 192 | 0,35 | 0,45979 | 0,508 |
| 8 | 256 | 0,35 | 0,45979 | 0,573 |
| 8 | 320 | 0,35 | 0,45979 | 0,585 |
| 8 | 256 | 0,55 | 0,45979 | 0,597 |
| 8,4 | 192 | 0,35 | 0,47224 | 0,538 |

Stime per spline cubica di x centrale, con y nullo per riflessione. Il controllo temporale delimita il salto sul primo anello fra τ=0,45553 e 0,46040. Il valore interpolato all'asse è circa 0,45979. Le cifre indicano il confronto fra griglie, senza certificare l'errore fisico. La griglia uniforme a 192 e il caso 128 concentrato escono dalla finestra prima del salto. A 192 il dimezzamento del passo cambia la stima di meno di 10⁻⁷. Rispetto alla formulazione sincrona del 333, fra τ=0,1 e 0,5 a intervalli di 0,1 lo scarto massimo di x centrale è 0,000044 circa. Entrambe le formulazioni condividono dati, simmetrie e parti della diagnostica.

## Natura dello zero

Nel caso c=8 il primo anello passa da 1 a 2 giri mentre a r≈1,2 il conteggio resta 1 nella finestra comune. Su u=0 si segue x(t,r₀)=0. L'indice locale ha segno di x_r y_u per parità. È negativo nei campioni esaminati del ramo concentrato. La velocità coordinata v=−x_t/x_r dà la norma del vettore tangente

    g_tt + 2 g_tr v + g_rr v².

A N=256 ed ε=0,55 la norma resta positiva nei campioni da t=0,60 a 0,95, da circa 1821 a 6,72. La traiettoria degli zeri è di tipo spazio. Sono eventi in cui il campo si annulla a raggi diversi. Non rappresentano la traiettoria causale di materia o di un segnale. La topologia dello spaziotempo resta indeterminata.

## Energia

Per una sezione armonica si integra in r<0,6 e su tutto il cerchio con dVol=4πr²T√det(g_ru base) dr du. Si usa il determinante del blocco 2×2 spaziale (r,u). La densità totale è (|π|²+|DQ|²)/2+V. La parte di gradiente della fase è

    e_fase = |x Dy−y Dx|² / [2(x²+y²)].

Nel codice il denominatore x²+y² è protetto a 10⁻³⁰ nella sola diagnosi. Non ha senso assegnare una fase allo zero. Questa decomposizione misura un contributo del gradiente e non una carica energetica topologica separata. A τ=0,4652 l'integrale della fase vale 4,68 su circa 38 833 totali. A 0,5852 vale 7,74 su 48 635, circa lo 0,016%. Il volume ha un bordo coordinato, la metrica cambia e il fondo è incluso. Non è energia ADM, né una misura di flusso netto verso l'esterno.

Separando l'interazione X(φ²+a²)/4 dal potenziale proprio di x,y, il termine che contribuisce alla variazione locale dell'energia di x,y è

    P = −(φ²+a²)(x π_x+y π_y)/2.

Al centro a=y=0. L'integrale temporale di P per unità locale di volume sale da 0 a circa 19,38 presso il passaggio e ridiscende a 9,93 a τ=0,5082. Il segno cambia perché x attraversa zero. Questo è soltanto il lavoro del termine di interazione nella convenzione scelta. Restano flussi, lavoro della geometria e variazione dell'energia di interazione. Non si può attribuire causalmente al salto un freno o un'accelerazione del collasso senza un controllo controfattuale coerente.
