# Schede degli errori dell'agente v2 (campione)

Documento generato da `uv run python scripts/error_sample.py`: non modificarlo a mano.
Le annotazioni vanno in `docs/error_annotations.csv` (D-027).

- Commit: `75af1af673f0c39c159139bf7f5f5cc8732797d3` (nessuna modifica non committata)
- Run: `2026-11-04_132928_agent-v2-react-high_ALL`
- Campione casuale con seed 27, stratificato per strada: 20 su 313 accettata (risposta veloce = MFS = Lesk+emb), 30 su 710 ciclo ReAct, risposta data, 10 su 83 ripiego dopo un ciclo tagliato o non valido.
- In ogni scheda: la frase come la vede il modello, con la parola fra parentesi quadre;
  i sensi candidati (G = gold, X = risposta della v2); i voti del router; le chiamate
  ai tool del ciclo ReAct con il loro output.

## Accettata (risposta veloce = MFS = Lesk+emb)

### 1. policy (noun), `semeval2013.d000.s027.t002`

> We 're getting into the big leagues , said Carlos Manuel Rodriguez , vice president for global [policy] at Conservation International .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | policy.n.01 | a plan of action adopted by an individual or social group |
| G | 2 | policy.n.02 | a line of argument rationalizing the course of action of a government |
|  | 3 | policy.n.03 | written contract or certificate of insurance |

### 2. game (noun), `semeval2013.d001.s009.t004`

> But the game , despite being headed for halftime , was not more decidedand the Maccabees tried to remind the Vitorians that not just anybody wins on their court , and with the ` hand of Elias ' putting the pressure on , they managed to get involved in the [game] .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | game.n.01 | a contest with rules to determine a winner |
| G | 2 | game.n.02 | a single play of a sport or other contest |
|  | 3 | game.n.03 | an amusement or pastime |
|  | 4 | game.n.04 | animal hunted for food or sport |
|  | 5 | game.n.05 | (tennis) a division of play during which one player serves |
|  | 6 | game.n.06 | (games) the score at a particular point or the score needed to win |
|  | 7 | game.n.07 | the flesh of wild animals that is used for food |
|  | 8 | plot.n.01 | a secret scheme to do something (especially something underhand or illegal) |
|  | 9 | game.n.09 | the game equipment needed in order to play a particular game |
|  | 10 | game.n.10 | your occupation or line of work |
|  | 11 | game.n.11 | frivolous or trifling behavior |

### 3. period (noun), `semeval2013.d001.s013.t000`

> The Alavas worked themselves to the bone in the last [period] , and English and San Emeterio ( 65-75 ) had already made it clear that they were not going to let anyone take away what they had earned during the first thirty minutes .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | time_period.n.01 | an amount of time |
| G | 2 | period.n.02 | the interval taken to complete one cycle of a regularly repeating phenomenon |
|  | 3 | period.n.03 | (ice hockey) one of three divisions into which play is divided in hockey games |
|  | 4 | period.n.04 | a unit of geological time during which a system of rocks formed |
|  | 5 | period.n.05 | the end or completion of something |
|  | 6 | menstruation.n.01 | the monthly discharge of blood from the uterus of nonpregnant women from puberty to menopause; ; --Hippocrates; --Aristotle |
|  | 7 | period.n.07 | a punctuation mark (.) placed at the end of a declarative sentence to indicate a full stop or after abbreviations |

### 4. technology (noun), `semeval2013.d002.s010.t000`

> [Technology] securities have thereby lost some ground .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | technology.n.01 | the practical application of science to commerce or industry |
| G | 2 | engineering.n.02 | the discipline dealing with the art or science of applying scientific knowledge to practical problems |

### 5. game (noun), `semeval2013.d010.s013.t001`

> Almost near the centennial number is Carles Puyol , with 97 [games] .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | game.n.01 | a contest with rules to determine a winner |
| G | 2 | game.n.02 | a single play of a sport or other contest |
|  | 3 | game.n.03 | an amusement or pastime |
|  | 4 | game.n.04 | animal hunted for food or sport |
|  | 5 | game.n.05 | (tennis) a division of play during which one player serves |
|  | 6 | game.n.06 | (games) the score at a particular point or the score needed to win |
|  | 7 | game.n.07 | the flesh of wild animals that is used for food |
|  | 8 | plot.n.01 | a secret scheme to do something (especially something underhand or illegal) |
|  | 9 | game.n.09 | the game equipment needed in order to play a particular game |
|  | 10 | game.n.10 | your occupation or line of work |
|  | 11 | game.n.11 | frivolous or trifling behavior |

### 6. status (noun), `semeval2013.d011.s001.t010`

> Immigration policy under Nicolas Sarkozy was criticised from various aspects a congestion of police , legal and administrative services subjected to a policy of numbers and the compatibility of that policy with the self-proclaimed [status] of the country as the country of French human rights .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: sisters
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | status.n.01 | the relative position or standing of things or especially persons in a society |
| G | 2 | condition.n.01 | a state at a particular time |

### 7. stop (verb), `semeval2015.d003.s007.t002`

> Cerenia is an anti-emetic , this means that it [stops] vomiting .

- Gold: senso 3, 5; risposta: senso 2; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 2; voto Lesk+emb: 2; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | stop.v.01 | come to a halt, stop moving |
| X | 2 | discontinue.v.01 | put an end to a state or an activity |
| G | 3 | stop.v.03 | stop from happening or developing |
|  | 4 | stop.v.04 | interrupt a trip |
| G | 5 | stop.v.05 | cause to stop |
|  | 6 | break.v.10 | prevent completion |
|  | 7 | check.v.18 | hold back, as of a danger or an enemy; check the expansion or influence of |
|  | 8 | intercept.v.01 | seize on its way |
|  | 9 | end.v.01 | have an end, in a temporal, spatial, or quantitative sense; either spatial or metaphorical |
|  | 10 | barricade.v.01 | render unsuitable for passage |
|  | 11 | hold_on.v.02 | stop and wait, as if awaiting further instructions or developments |

### 8. dosage (noun), `semeval2015.d003.s021.t005`

> Cerenia was generally well tolerated when administered daily at [dosages] up to 5 times the recommended doses for an extended period of time ( up to 3 times the recommended maximum duration of treatment ) .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | dose.n.02 | the quantity of an active agent (substance or radiation) taken in or absorbed at any one time |
| G | 2 | dose.n.01 | a measured portion of medicine taken at any one time |

### 9. just (adv), `senseval2.d000.s012.t005`

> We 've tried to train the youngsters , but they have their discos and their dances , and they [just] drift away . ``

- Gold: senso 4; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | merely.r.01 | and nothing more |
|  | 2 | precisely.r.01 | indicating exactness or preciseness |
|  | 3 | just.r.03 | only a moment ago |
| G | 4 | just.r.04 | absolutely |
|  | 5 | barely.r.01 | only a very short time before; ; ; ; ; - W.B.Yeats |
|  | 6 | just.r.06 | exactly at this moment or the moment described |

### 10. art (noun), `senseval2.d000.s016.t003`

> It is easy to see why the ancient [art] is on the ropes .

- Gold: senso 3; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | art.n.01 | the products of human creativity; works of art collectively |
|  | 2 | art.n.02 | the creation of beautiful or significant things |
| G | 3 | art.n.03 | a superior skill that you can learn by study and practice and observation |
|  | 4 | artwork.n.01 | photographs or other visual representations in a printed publication |

### 11. solemn (adj), `senseval2.d000.s031.t003`

> Ringers , she added , are `` filled with the [solemn] intoxication that comes of intricate ritual faultlessly performed . `` ``

- Gold: senso 2; risposta: senso 1; relazione in WordNet: sisters
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | grave.s.01 | dignified and somber in manner or character and committed to keeping promises |
| G | 2 | earnest.s.01 | characterized by a firm and humorless belief in the validity of your opinions |

### 12. joy (noun), `senseval2.d000.s050.t005`

> It hopes to speak to students at theological colleges about the [joys] of bell ringing and will shortly publish a booklet for every vicar in the country entitled , `` The Bells in Your Care . ``

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | joy.n.01 | the emotion of great happiness |
| G | 2 | joy.n.02 | something or someone that provides a source of happiness |

### 13. control (verb), `senseval2.d001.s025.t005`

> Equally important , the initial discovery of the gene that [controls] retinal cell growth , made by a Boston doctor named Thaddeus Dryja , has opened a field of cancer study , which in recent months has exploded .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | control.v.01 | exercise authoritative control or power over |
| G | 2 | control.v.02 | lessen the intensity of; temper; hold in restraint; hold or keep within limits |
|  | 3 | operate.v.03 | handle and cause to function |
|  | 4 | manipulate.v.05 | control (others or oneself) or influence skillfully, usually to one's advantage |
|  | 5 | control.v.05 | check or regulate (a scientific experiment) by conducting a parallel experiment or comparing with another standard |
|  | 6 | control.v.06 | verify by using a duplicate register for comparison |
|  | 7 | see.v.10 | be careful or certain to do something; make certain of something |
|  | 8 | master.v.04 | have a firm understanding or knowledge of; be on top of |

### 14. new (adj), `senseval2.d001.s090.t014`

> Already two major pharmaceutical companies , the Squibb unit of Bristol-Myers Squibb Co. and Hoffmann-La Roche Inc. , are collaborating with gene hunters to turn the anticipated cascade of discoveries into predictive tests and , maybe , [new] therapies .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | new.a.01 | not of long duration; having just (or relatively recently) come into being or been made or acquired or discovered |
| G | 2 | fresh.s.03 | original and of a kind not seen before |
|  | 3 | raw.s.11 | lacking training or experience |
|  | 4 | new.s.03 | having no previous example or precedent or parallel |
|  | 5 | new.s.04 | other than the former one(s); different |
|  | 6 | new.a.06 | unaffected by use or exposure |
|  | 7 | newfangled.s.01 | (of a new kind or fashion) gratuitously new |
|  | 8 | new.s.06 | in use after medieval times |
|  | 9 | modern.s.04 | used of a living language; being the current stage in its development |
|  | 10 | new.s.08 | (of crops) harvested at an early stage of development; before complete maturity |
|  | 11 | new.s.09 | unfamiliar |

### 15. minimize (verb), `senseval2.d002.s019.t007`

> It is nice for teachers to think they are engaged in `` personality development `` and even nicer to [minimize] those irksome tests with often disappointing results .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | minimize.v.01 | make small or insignificant |
| G | 2 | understate.v.01 | represent as less significant or important |
|  | 3 | minimize.v.03 | cause to seem less serious; play down |

### 16. insist (verb), `senseval3.d000.s025.t005`

> And when the stranger found out that Phil was on the way to one of his favorite bars , he [insisted] on offering to buy drinks for both of them .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | insist.v.01 | be emphatic or resolute and refuse to budge |
| G | 2 | importune.v.01 | beg persistently and urgently |
|  | 3 | insist.v.03 | assert to be true |

### 17. cent (noun), `senseval3.d000.s042.t001`

> It wo n't cost you a [cent] , Phil .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | cent.n.01 | a fractional monetary unit of several countries |
| G | 2 | penny.n.02 | a coin worth one-hundredth of the value of the basic unit |

### 18. political (adj), `senseval3.d001.s009.t004`

> 1 -RRB- Voters can `` buy `` one of two brands when they select their [political] agents -- a Republican brand that believes in the minimalist state and in the virtues of private markets over the vices of public action , and a Democratic brand that believes in big government and in public intervention to remedy the excesses attendant to the pursuit of private interest .

- Gold: senso 3; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | political.a.01 | involving or characteristic of politics or parties or politicians; - Daniel Goleman |
|  | 2 | political.a.02 | of or relating to your views about social relationships involving authority or power |
| G | 3 | political.a.03 | of or relating to the profession of governing |

### 19. office (noun), `senseval3.d001.s039.t008`

> Finally , as shown in the table , Democrats allocate a higher proportion of their personal staffs to district [offices] -- where local benefit-seeking duties matter more and national policy making activities matter less relative to Washington offices .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | office.n.01 | place of business where professional or clerical duties are performed |
| G | 2 | agency.n.01 | an administrative unit of government |
|  | 3 | function.n.03 | the actions and activities assigned to or required or expected of a person or group |
|  | 4 | office.n.04 | (of a government or government official) holding an office means being in power |
|  | 5 | office.n.05 | professional or clerical workers in an office |
|  | 6 | office.n.06 | a religious rite or service prescribed by ecclesiastical authorities |
|  | 7 | position.n.06 | a job in an organization |

### 20. picture (noun), `senseval3.d002.s103.t001`

> When I saw the [pictures] of 880 and the Bay Bridge , I began to cry .

- Gold: senso 10; risposta: senso 1; relazione in WordNet: sisters
- Risposta veloce: 1; voto MFS: 1; voto Lesk+emb: 1; strada: accepted

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | picture.n.01 | a visual representation (of an object or scene or person or abstraction) produced on a surface |
|  | 2 | painting.n.01 | graphic art consisting of an artistic composition made by applying paints to a surface |
|  | 3 | mental_picture.n.01 | a clear and telling mental image |
|  | 4 | picture.n.04 | a situation treated as an observable object |
|  | 5 | picture.n.05 | illustrations used to decorate or explain a text |
|  | 6 | movie.n.01 | a form of entertainment that enacts a story by sound and a sequence of images giving the illusion of continuous movement |
|  | 7 | video.n.01 | the visible part of a television transmission |
|  | 8 | word_picture.n.01 | a graphic or vivid verbal description |
|  | 9 | picture.n.09 | a typical example of some state or quality |
| G | 10 | photograph.n.01 | a representation of a person or scene in the form of a print or transparent slide; recorded by a camera on light-sensitive material |

## Ciclo ReAct, risposta data

### 21. discover (verb), `semeval2007.d001.s006.t003`

> Although started in 1965 , Wedtech did n't really get rolling until 1975 , when Mr. Neuberger [discovered] the federal government 's Section 8 A minority business program .

- Gold: senso 5; risposta: senso 2; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 2; voto Lesk+emb: 4; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | detect.v.01 | discover or determine the existence, presence, or fact of |
| X | 2 | learn.v.02 | get to know or become aware of, usually accidentally |
|  | 3 | discover.v.03 | make a discovery, make a new finding |
|  | 4 | discover.v.04 | make a discovery |
| G | 5 | fall_upon.v.01 | find unexpectedly |
|  | 6 | unwrap.v.02 | make known to the public information that was previously known only to a few people or that was meant to be kept a secret |
|  | 7 | discover.v.07 | see for the first time; make a discovery |
|  | 8 | identify.v.05 | identify as in botany or biology, for example |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: get
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.219 (similarity 0.207, frequency 0.232)
  2: 0.215 (similarity 0.197, frequency 0.232)
  3: 0.183 (similarity 0.166, frequency 0.200)
  4: 0.223 (similarity 0.267, frequency 0.179)
  5: 0.087 (similarity 0.101, frequency 0.074)
  6: 0.155 (similarity 0.257, frequency 0.053)
  7: 0.071 (similarity 0.122, frequency 0.021)
  8: 0.068 (similarity 0.125, frequency 0.011)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - Again , he may [discover] embodied within its texture a theme or idea that has been presented elsewhere and at other times in various ways .
  - Forced to realize that this was the end of a very short line I scanned a road marker and [discovered] what the end of a slightly longer line would be for the old Mexican : Moriarty , New Mexico .
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - But one day , she expected , he would somehow [discover] , without her having to tell him , that there was such a woman in the world ; a woman who was willing to give him love , faith ...
  - The reporters had not yet [discovered] that this was his hideaway .
  ```

### 22. refer (verb), `semeval2007.d002.s025.t000`

> To wit , my maiden voyage and novitiates are [referred] to as virgins began at dawn on a dew-sodden fairway and ended at noon in a soggy field .

- Gold: senso 3; risposta: senso 7; relazione in WordNet: unrelated
- Risposta veloce: 7; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | mention.v.01 | make reference to |
|  | 2 | refer.v.02 | be relevant to |
| G | 3 | refer.v.03 | think of, regard, or classify under a subsuming principle or with a general group or in relation to another |
|  | 4 | refer.v.04 | send or direct for treatment, information, or a decision |
|  | 5 | consult.v.02 | seek information from |
|  | 6 | denote.v.02 | have as a meaning |
| X | 7 | refer.v.07 | use a name to designate |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: virgin
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.246 (similarity 0.181, frequency 0.310)
  2: 0.134 (similarity 0.001, frequency 0.268)
  3: 0.096 (similarity 0.008, frequency 0.183)
  4: 0.082 (similarity 0.066, frequency 0.099)
  5: 0.064 (similarity 0.057, frequency 0.070)
  6: 0.111 (similarity 0.165, frequency 0.056)
  7: 0.018 (similarity 0.021, frequency 0.014)
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - The personal pronouns and substitute one are normally unstressed because they [refer] to what is prominent in the immediate context .
  - The percentage of Federal participation in such costs for any State is [referred] to in the law as that State 's `` Federal share '' .
  ```
- **semcor_examples**(sense=7)

  ```
  No SemCor sentence is annotated with sense 7.
  ```

### 23. united_states (noun), `semeval2013.d000.s014.t000`

> The [United States] is not going to do a deal without the major developing countries stepping up and taking action , said Stern , who also complained that the text did not do enough to make sure the cuts could be verified by outside observers .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | united_states.n.01 | North American republic containing 50 states - 48 conterminous states in North America plus Alaska in northwest North America and the Hawaiian Islands in the Pacific Ocean; achieved independence in 1776 |
| G | 2 | united_states_government.n.01 | the executive and legislative and judicial branches of the federal government of the United States |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.551 (similarity 0.396, frequency 0.706)
  2: 0.261 (similarity 0.228, frequency 0.294)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - ... interference in Africa and Asia and even in Latin America ( though limited in Latin America by the special interest of the [United States] as expressed in the Monroe Doctrine , itself from the outset related to European politics and long dependent upon the `` ...
  - He had attended three universities in the [United States] .
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - Daniel M. Friedman argued the cause for the [United States] .
  - ... sea water , brackish water , and other mineralized or chemically charged water , and the term ' United States ' extends to and includes the District of Columbia , the Commonwealth of Puerto Rico , and the territories and possessions of the [United States] .
  ```

### 24. hand (noun), `semeval2013.d001.s009.t002`

> But the game , despite being headed for halftime , was not more decidedand the Maccabees tried to remind the Vitorians that not just anybody wins on their court , and with the ` [hand] of Elias ' putting the pressure on , they managed to get involved in the game .

- Gold: senso 1; risposta: senso 4; relazione in WordNet: unrelated
- Risposta veloce: 4; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | hand.n.01 | the (prehensile) extremity of the superior limb |
|  | 2 | hired_hand.n.01 | a hired laborer on a farm or ranch |
|  | 3 | handwriting.n.01 | something written by hand |
| X | 4 | hand.n.04 | ability |
|  | 5 | hand.n.05 | a position given by its location to the side of an object |
|  | 6 | hand.n.06 | the cards held in a card game by a given player at any given time |
|  | 7 | hand.n.07 | one of two sides of an issue |
|  | 8 | hand.n.08 | a rotating pointer on the face of a timepiece |
|  | 9 | hand.n.09 | a unit of length equal to 4 inches; used in measuring horses |
|  | 10 | hand.n.10 | a member of the crew of a ship |
|  | 11 | bridge_player.n.01 | a card player in a game of bridge |
|  | 12 | hand.n.12 | a round of applause to signify approval |
|  | 13 | hand.n.13 | terminal part of the forelimb in certain vertebrates (e.g. apes or kangaroos); - Springfield (Mass.) Union |
|  | 14 | hand.n.14 | physical assistance |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: try
  5: -
  6: game, try
  7: -
  8: -
  9: -
  10: -
  11: game
  12: -
  13: -
  14: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.517 (similarity 0.156, frequency 0.878)
  2: 0.044 (similarity 0.064, frequency 0.024)
  3: 0.044 (similarity 0.069, frequency 0.020)
  4: 0.050 (similarity 0.084, frequency 0.016)
  5: 0.033 (similarity 0.054, frequency 0.012)
  6: 0.179 (similarity 0.350, frequency 0.008)
  7: 0.008 (similarity 0.008, frequency 0.008)
  8: 0.113 (similarity 0.218, frequency 0.008)
  9: 0.065 (similarity 0.126, frequency 0.004)
  10: 0.107 (similarity 0.211, frequency 0.004)
  11: 0.243 (similarity 0.482, frequency 0.004)
  12: 0.082 (similarity 0.159, frequency 0.004)
  13: 0.050 (similarity 0.096, frequency 0.004)
  14: -0.001 (similarity -0.007, frequency 0.004)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - With his free [hand] he pulled a pad and pencil toward him and began to make notes as he listened , saying , `` Uh-huh '' and `` I see '' at intervals .
  - [Hands] on Bible , seaman Lodley and carpenter Staffe swore that Juet had tried to persuade them to keep muskets and swords in their cabins .
  ```
- **semcor_examples**(sense=4)

  ```
  SemCor sentences with sense 4:
  - It was evident that a captain should remain at his desk , directing with a firm [hand] and keeping a firm seat .
  - ... one could have peeked in at him through one of his windows - as though this broken nosed man with the muscular arms and wrestler 's neck was merely the caretaker trying his [hand] at the boss 's work .
  ```

### 25. tie (noun), `semeval2013.d003.s013.t002`

> Major U.S. firms such as Chevron and ConocoPhillips , which have cultivated close [ties] with the Iraqi Oil Ministry and have provided technical advice in recent years , walked away empty-handed .

- Gold: senso 6; risposta: senso 2; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 2; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | necktie.n.01 | neckwear consisting of a long narrow piece of material worn (mostly by men) under a collar and tied in knot at the front |
| X | 2 | affiliation.n.01 | a social or business relationship |
|  | 3 | tie.n.03 | equality of score in a contest |
|  | 4 | tie.n.04 | a horizontal beam used to prevent two other structural members from spreading apart or separating |
|  | 5 | link.n.02 | a fastener that serves to join or connect |
| G | 6 | draw.n.03 | the finish of a contest in which the score is tied and the winner is undecided |
|  | 7 | tie.n.07 | (music) a slur over two notes of the same pitch; indicates that the note is to be sustained for their combined time value |
|  | 8 | tie.n.08 | one of the cross braces that support the rails on a railway track |
|  | 9 | tie.n.09 | a cord (or string or ribbon or wire etc.) with which something is tied |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: close
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.174 (similarity 0.087, frequency 0.261)
  2: 0.231 (similarity 0.244, frequency 0.217)
  3: 0.132 (similarity 0.090, frequency 0.174)
  4: 0.118 (similarity 0.149, frequency 0.087)
  5: 0.066 (similarity 0.044, frequency 0.087)
  6: 0.056 (similarity 0.068, frequency 0.043)
  7: 0.073 (similarity 0.102, frequency 0.043)
  8: 0.070 (similarity 0.096, frequency 0.043)
  9: 0.046 (similarity 0.049, frequency 0.043)
  ```

### 26. reaction (noun), `semeval2013.d005.s018.t004`

> The defense lawyers also claim , for example , that Mr. Hayes may have been prejudiced when Judge Blue declined to allow them to test potential jurors ' [reactions] by showing them grisly crime-scene photographs during jury selection .

- Gold: senso 2; risposta: senso 5; relazione in WordNet: unrelated
- Risposta veloce: 5; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | chemical_reaction.n.01 | (chemistry) a process in which one or more substances are changed into others |
| G | 2 | reaction.n.02 | an idea evoked by some experience |
|  | 3 | reaction.n.03 | a bodily process occurring due to the effect of some antecedent stimulus or agent |
|  | 4 | reaction.n.04 | (mechanics) the equal and opposite force that is produced when any force is applied to a body |
| X | 5 | reaction.n.05 | a response that reveals a person's feelings or attitude |
|  | 6 | reaction.n.06 | extreme conservatism in political or social matters |
|  | 7 | reaction.n.07 | doing something in opposition to another way of doing it that you don't like |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.416 (similarity 0.202, frequency 0.629)
  2: 0.191 (similarity 0.205, frequency 0.177)
  3: 0.184 (similarity 0.239, frequency 0.129)
  4: 0.088 (similarity 0.159, frequency 0.016)
  5: 0.100 (similarity 0.184, frequency 0.016)
  6: 0.114 (similarity 0.211, frequency 0.016)
  7: 0.072 (similarity 0.129, frequency 0.016)
  ```
- **semcor_examples**(sense=5)

  ```
  No SemCor sentence is annotated with sense 5.
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - Andrei remembered that his own [reaction] had been one of indifference .
  - Since emotional [reactions] in the higher vertebrates depend on individual experience and are aroused in man , in addition , by complex symbols , one would expect that the hypothalamus could be excited from the cortex .
  ```

### 27. result (noun), `semeval2013.d008.s006.t001`

> Two related things stand out in the [results] of this year 's poll , taken in September and early October .

- Gold: senso 1; risposta: senso 3; relazione in WordNet: unrelated
- Risposta veloce: 3; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | consequence.n.01 | a phenomenon that follows and is caused by some previous phenomenon |
|  | 2 | solution.n.02 | a statement that solves a problem or explains how to solve the problem |
| X | 3 | result.n.03 | something that results |
|  | 4 | resultant_role.n.01 | the semantic role of the noun phrase whose referent exists only by virtue of the activity denoted by the verb in the clause |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.440 (similarity 0.263, frequency 0.618)
  2: 0.164 (similarity 0.136, frequency 0.191)
  3: 0.192 (similarity 0.201, frequency 0.184)
  4: 0.029 (similarity 0.050, frequency 0.007)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - One [result] was to nationalize much that had been regarded as the law of nations .
  - The first [result] of Heidenstam 's long sojourn abroad was a volume of poems , Pilgrimage and Wander Years ( Vallfart och vandringsar ) , published in 1888 .
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - What effort do you make to assess [results] of your program ?
  - The important [result] , however , was that Juet and Francis Clemens , the deposed boatswain , became Hudson 's sworn enemies .
  ```

### 28. system (noun), `semeval2013.d008.s025.t001`

> Some 58 % agree that the market economy is the only [system] that will make their country developed , up from 47 % last year .

- Gold: senso 4; risposta: senso 2; relazione in WordNet: unrelated
- Risposta veloce: 4; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | system.n.01 | instrumentality that combines interrelated interacting artifacts designed to work as a coherent entity |
| X | 2 | system.n.02 | a group of independent but interrelated elements comprising a unified whole |
|  | 3 | system.n.03 | (physical chemistry) a sample of matter in which substances in different phases are in equilibrium |
| G | 4 | system.n.04 | a complex of methods or rules governing behavior |
|  | 5 | arrangement.n.03 | an organized structure for arranging or classifying |
|  | 6 | system.n.06 | a group of physiologically or anatomically related organs or parts |
|  | 7 | system.n.07 | a procedure or process for obtaining an objective |
|  | 8 | system.n.08 | the living body considered as made up of interdependent components forming a unified whole |
|  | 9 | organization.n.05 | an ordered manner; orderliness by virtue of being methodical and well organized |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: country
  3: -
  4: -
  5: -
  6: -
  7: -
  8: make
  9: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.220 (similarity 0.077, frequency 0.364)
  2: 0.191 (similarity 0.184, frequency 0.198)
  3: 0.106 (similarity 0.089, frequency 0.124)
  4: 0.096 (similarity 0.101, frequency 0.091)
  5: 0.101 (similarity 0.128, frequency 0.074)
  6: 0.102 (similarity 0.138, frequency 0.066)
  7: 0.075 (similarity 0.093, frequency 0.058)
  8: 0.062 (similarity 0.108, frequency 0.017)
  9: 0.063 (similarity 0.117, frequency 0.008)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - Consider adopting a [system] of holidays in which time off is granted with an eye to minimum inconvenience to the operation of the plant .
  - In municipal [systems] we tend to view what is called positivism as fundamentally a movement to democratize policy by increasing the power of parliament - the elected representatives - at the expense of the more conservative judiciary .
  ```
- **semcor_examples**(sense=4)

  ```
  SemCor sentences with sense 4:
  - International law had to fit the conditions of Europe , and nothing that could not fit this [system] , or the interests of the great European nations collectively , could possibly emerge as law in any meaningful sense .
  - ... expressed in the Monroe Doctrine , itself from the outset related to European politics and long dependent upon the `` balance of power '' [system] in Europe ) was necessary in order to preserve both common economic values and the European `` balance '' itself ...
  ```

### 29. leadership (noun), `semeval2013.d008.s027.t002`

> Brazil is the country which exercises most [leadership] in the region , mentioned by 19 % of respondents ( up from 18 % last year ) , followed by the United States ( 9 % , unchanged from last year ) and Venezuela ( 9 % , down from 11 % last year ) .

- Gold: senso 4; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 3; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | leadership.n.01 | the activity of leading |
|  | 2 | leadership.n.02 | the body of people who lead a group |
|  | 3 | leadership.n.03 | the status of a leader |
| G | 4 | leadership.n.04 | the ability to lead |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.301 (similarity 0.218, frequency 0.385)
  2: 0.203 (similarity 0.137, frequency 0.269)
  3: 0.170 (similarity 0.148, frequency 0.192)
  4: 0.099 (similarity 0.044, frequency 0.154)
  ```
- **related_senses**(sense=1)

  ```
  Sense 1:
  synonyms: leading
  more general: activity (any specific behavior)
  more specific: helm, lead, trend setting
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - Then , not many years later , the Un-American Activities Committee , under the [leadership] of Martin Dies , pilloried hundreds of decent , patriotic citizens .
  - This hysteria reached its height under the [leadership] of Senator Joseph McCarthy .
  ```

### 30. presence (noun), `semeval2013.d010.s019.t001`

> On the national side , with less than 30 [presences] , there are Roy Miller with 26 , Winston Parks with 26 , Gabriel Badilla with 25 and Roy Myrie with 23 .

- Gold: senso 6; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 6; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | presence.n.01 | the state of being present; current existence |
|  | 2 | presence.n.02 | the immediate proximity of someone or something |
|  | 3 | presence.n.03 | an invisible spiritual being felt to be nearby |
|  | 4 | presence.n.04 | the impression that something is present |
|  | 5 | bearing.n.03 | dignified manner or conduct |
| G | 6 | presence.n.06 | the act of being present |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.359 (similarity 0.058, frequency 0.660)
  2: 0.081 (similarity 0.012, frequency 0.149)
  3: 0.071 (similarity 0.078, frequency 0.064)
  4: 0.035 (similarity 0.007, frequency 0.064)
  5: 0.055 (similarity 0.068, frequency 0.043)
  6: 0.006 (similarity -0.010, frequency 0.021)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - ... , since the decision to join a worshiping group requires some motive force , but faith is not a sufficient condition for joining ; the [presence] of other members of similar social and economic level is the sufficient condition .
  - The [presence] of genuine mimesis in art is marked by the persistence with which the work demands attention and compels valuation even though it is but vaguely understood .
  ```
- **semcor_examples**(sense=6)

  ```
  No SemCor sentence is annotated with sense 6.
  ```

### 31. fear (noun), `semeval2013.d011.s007.t000`

> In 2005 , the [fear] of invasion of the national territory by hordes of Polish plumbers was felt both on the Left and on the Right .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | fear.n.01 | an emotion experienced in anticipation of some specific pain or danger (usually accompanied by a desire to flee or fight) |
| G | 2 | concern.n.02 | an anxious feeling |
|  | 3 | fear.n.03 | a feeling of profound respect for someone or something |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: feel
  3: feel
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.590 (similarity 0.289, frequency 0.892)
  2: 0.142 (similarity 0.188, frequency 0.096)
  3: 0.063 (similarity 0.115, frequency 0.012)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - The first rattle of the machine guns , at 7 : 10 in the evening , roused around me the varied voices and faces of [fear] .
  - Throughout the land their hit-and-run terrorists spread [fear] of ambush and death .
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - She had skipped her lunch hour in the [fear] that he might call while she was out .
  - ... industry 's product price has been kept below the `` profit maximizing '' and `` entry limiting '' prices due to [fears] of public reaction , the profit seeking producers have an interest in offering little real resistance to wage demands ...
  ```

### 32. box (noun), `semeval2015.d001.s048.t004`

> Then your focus will go to an input text [box] where you can type your function .

- Gold: senso 5; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 5; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | box.n.01 | a (usually rectangular) container; may have a lid |
|  | 2 | box.n.02 | private area in a theater or grandstand where a small group can watch the performance |
|  | 3 | box.n.03 | the quantity contained in a box |
|  | 4 | corner.n.08 | a predicament from which a skillful or graceful escape is impossible |
| G | 5 | box.n.05 | a rectangular drawing |
|  | 6 | box.n.06 | evergreen shrubs or small trees |
|  | 7 | box.n.07 | any one of several designated areas on a ball field where the batter or catcher or coaches are positioned |
|  | 8 | box.n.08 | the driver's seat on a coach |
|  | 9 | box.n.09 | separate partitioned area in a public place for a few people |
|  | 10 | box.n.10 | a blow with the hand (usually on the ear) |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.487 (similarity 0.421, frequency 0.553)
  2: 0.213 (similarity 0.235, frequency 0.191)
  3: 0.168 (similarity 0.250, frequency 0.085)
  4: 0.030 (similarity 0.018, frequency 0.043)
  5: 0.137 (similarity 0.252, frequency 0.021)
  6: 0.131 (similarity 0.240, frequency 0.021)
  7: 0.145 (similarity 0.269, frequency 0.021)
  8: 0.040 (similarity 0.059, frequency 0.021)
  9: 0.090 (similarity 0.159, frequency 0.021)
  10: 0.064 (similarity 0.107, frequency 0.021)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - A refuse bin at the Dumont turned up a florist 's [box] - a very long box for very long stemmed flowers .
  - A refuse bin at the Dumont turned up a florist 's box - a very long [box] for very long stemmed flowers .
  ```
- **semcor_examples**(sense=5)

  ```
  No SemCor sentence is annotated with sense 5.
  ```

### 33. study (noun), `semeval2015.d003.s016.t001`

> The results of the [studies] showed that Cerenia was more effective than the placebo : less vomiting was seen in dogs that received the medicine than in dogs that received a placebo , both in the treatment or in the prevention of vomiting .

- Gold: senso 1; risposta: senso 3; relazione in WordNet: unrelated
- Risposta veloce: 3; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | survey.n.01 | a detailed critical inspection |
|  | 2 | study.n.02 | applying the mind to learning and understanding a subject (especially by reading) |
| X | 3 | report.n.01 | a written document describing the findings of some individual or group |
|  | 4 | study.n.04 | a state of deep mental absorption |
|  | 5 | study.n.05 | a room used for reading and writing and studying |
|  | 6 | discipline.n.01 | a branch of knowledge |
|  | 7 | sketch.n.01 | preliminary drawing for later elaboration |
|  | 8 | cogitation.n.02 | attentive consideration and meditation |
|  | 9 | study.n.09 | someone who memorizes quickly and easily (as the lines for a part in a play) |
|  | 10 | study.n.10 | a composition intended to develop one aspect of the performer's technique |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.415 (similarity 0.185, frequency 0.645)
  2: 0.113 (similarity 0.099, frequency 0.128)
  3: 0.224 (similarity 0.398, frequency 0.050)
  4: 0.176 (similarity 0.302, frequency 0.050)
  5: 0.127 (similarity 0.204, frequency 0.050)
  6: 0.170 (similarity 0.312, frequency 0.028)
  7: 0.115 (similarity 0.210, frequency 0.021)
  8: 0.107 (similarity 0.199, frequency 0.014)
  9: 0.014 (similarity 0.021, frequency 0.007)
  10: 0.114 (similarity 0.222, frequency 0.007)
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - This accords with the [study] by Maier and Spinrad .
  - Dr. Isaacs was so pleased with the quality of her biographical [study] of Sara Sullam that he considered submitting it to the Century Magazine or Harper 's but he decided that its Jewish subject probably would not interest them and published it ...
  ```

### 34. leave (verb), `senseval2.d000.s035.t009`

> When their changes are completed , and after they have worked up a sweat , ringers often skip off to the local pub , [leaving] worship for others below .

- Gold: senso 2; risposta: senso 6; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | leave.v.01 | go away from a place |
| G | 2 | leave.v.02 | go and leave behind, either intentionally or by neglect or forgetfulness |
|  | 3 | leave.v.03 | act or be so as to become in a specified state |
|  | 4 | leave.v.04 | leave unchanged or undisturbed or refrain from taking |
|  | 5 | exit.v.01 | move out of or depart from |
| X | 6 | leave.v.06 | make a possibility or provide opportunity for; permit to be attainable or cause to remain |
|  | 7 | leave.v.07 | have as a result or residue |
|  | 8 | leave.v.08 | remove oneself from an association with or participation in |
|  | 9 | entrust.v.02 | put into the care or protection of someone |
|  | 10 | bequeath.v.01 | leave or give by will after one's death |
|  | 11 | leave.v.11 | have left or have as a remainder |
|  | 12 | leave.v.12 | be survived by after one's death |
|  | 13 | impart.v.01 | transmit (knowledge or skills) |
|  | 14 | forget.v.04 | leave behind unintentionally |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  11: -
  12: -
  13: -
  14: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.275 (similarity 0.187, frequency 0.362)
  2: 0.129 (similarity 0.100, frequency 0.158)
  3: 0.141 (similarity 0.141, frequency 0.140)
  4: 0.088 (similarity 0.107, frequency 0.069)
  5: 0.116 (similarity 0.181, frequency 0.052)
  6: 0.054 (similarity 0.059, frequency 0.049)
  7: 0.116 (similarity 0.190, frequency 0.042)
  8: 0.128 (similarity 0.219, frequency 0.037)
  9: -0.002 (similarity -0.027, frequency 0.022)
  10: 0.084 (similarity 0.148, frequency 0.020)
  11: 0.086 (similarity 0.157, frequency 0.015)
  12: 0.080 (similarity 0.146, frequency 0.015)
  13: 0.035 (similarity 0.061, frequency 0.010)
  14: 0.033 (similarity 0.056, frequency 0.010)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - She 'd be through here , just no time at all - [leave] this kind of thing ' way behind .
  - No need [leave] a note with it , either - or maybe just something like , Do n't worry about me , I 'm going away to make a better life .
  ```
- **semcor_examples**(sense=6)

  ```
  SemCor sentences with sense 6:
  - He seems , by some unconscious division of labor , to have given them that one function and no other , [leaving] communication to the rest of the face .
  - ... set to shuttling again - only by conventional perspective ; that is , by being placed in such relation to the forms depicted within the illusion that these forms [left] no room for the typography except near the surface .
  ```

### 35. today (noun), `senseval2.d000.s040.t002`

> An entirely new band rings [today] at Great Torrington , several of whom are members of the congregation .

- Gold: senso 1; risposta: senso 2; relazione in WordNet: same-supersense
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | today.n.01 | the present time or age |
| X | 2 | today.n.02 | the day that includes the present moment (as opposed to yesterday or tomorrow) |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.481 (similarity 0.129, frequency 0.833)
  2: 0.189 (similarity 0.211, frequency 0.167)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - During the nineteenth century these views were protested by virtually all the Latin American writers , though ineffectively , just as the new nations of Africa and Asia protest them , with more effect , [today] .
  - ... inroads in the name of law enforcement into the protection which Congress has afforded to the marriage relationship , the Court [today] continues in the path charted by the recent decision in Wyatt v. United States , 362 U. S. 525 ...
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - He left a note propped on the desk asking her to call him sometime [today] , and drove home .
  - Sleepily , as if half reluctant to break the silence , he lifted his voice : `` Rhu-beb ni ice fresh rhu-beb [today] '' !
  ```

### 36. discovery (noun), `senseval2.d001.s005.t001`

> `` It 's a super-exciting set of [discoveries] , `` says Bert Vogelstein , a Johns Hopkins University researcher who has just found a gene pivotal to the triggering of colon cancer .

- Gold: senso 1, 3; risposta: senso 2; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | discovery.n.01 | the act of discovering something |
| X | 2 | discovery.n.02 | something that is discovered |
| G | 3 | discovery.n.03 | a productive insight |
|  | 4 | discovery.n.04 | (law) compulsory pretrial disclosure of documents relevant to a case; enables one side in a litigation to elicit information from the other side concerning the facts in the case |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.366 (similarity 0.232, frequency 0.500)
  2: 0.210 (similarity 0.190, frequency 0.231)
  3: 0.186 (similarity 0.141, frequency 0.231)
  4: 0.035 (similarity 0.031, frequency 0.038)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - He was stirred by the announcement of Volta 's [discovery] of chemical electricity and he immediately applied the voltaic pile to experiments with acids and alkalis .
  - He related events on earth to periodic celestial phenomena and indicated that the years of maximum inclination of the ecliptic coincided with the years of important electrical [discoveries] .
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - His chief [discovery] was important - the Great North ( later , the Hudson ) River - but it produced no northwest passage .
  - This must have been Hudson 's blackest [discovery] .
  ```

### 37. progress (verb), `senseval2.d001.s064.t006`

> If both copies of a second gene were then deleted , the polyps would [progress] to malignancy .

- Gold: senso 3; risposta: senso 1; relazione in WordNet: sisters
- Risposta veloce: 3; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | progress.v.01 | develop in a positive way |
|  | 2 | advance.v.01 | move forward, also in the metaphorical sense |
| G | 3 | build_up.v.02 | form or accumulate steadily |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.542 (similarity 0.363, frequency 0.722)
  2: 0.142 (similarity 0.062, frequency 0.222)
  3: 0.165 (similarity 0.275, frequency 0.056)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - As time has passed and science has [progressed] , the speed of military vehicles has increased , the range of missiles has been extended , the use of target-hunting noses on the projectiles has been adopted , and the range and ...
  - The Government will contract with an eligible applicant to pay up to one-half of the cost of approved exploration work as it [progresses] .
  ```
- **semcor_examples**(sense=3)

  ```
  No SemCor sentence is annotated with sense 3.
  ```

### 38. involve (verb), `senseval2.d001.s085.t004`

> Dr. Vogelstein hopes soon to isolate one on chromosome 18 , also [involved] in colon cancer .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: same-supersense
- Risposta veloce: 5; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | involve.v.01 | connect closely and often incriminatingly |
| G | 2 | involve.v.02 | engage as a participant |
|  | 3 | imply.v.05 | have as a necessary feature |
|  | 4 | necessitate.v.01 | require as useful, just, or proper |
|  | 5 | involve.v.05 | contain as a part |
|  | 6 | involve.v.06 | occupy or engage the interest of |
|  | 7 | involve.v.07 | make complex or intricate or complicated |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.259 (similarity 0.046, frequency 0.471)
  2: 0.167 (similarity 0.137, frequency 0.198)
  3: 0.179 (similarity 0.208, frequency 0.149)
  4: 0.152 (similarity 0.196, frequency 0.107)
  5: 0.099 (similarity 0.139, frequency 0.058)
  6: 0.014 (similarity 0.019, frequency 0.008)
  7: 0.080 (similarity 0.152, frequency 0.008)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - A recent study indicated that 85 per cent of the nation 's largest corporations conducted educational programs [involving] some class meetings and examinations .
  - This section prevents the military departments and the Office of Civil and Defense Mobilization from carrying out certain transactions [involving] real property unless they come into agreement with the Committees on Armed Services of the Senate and the House of Representatives .
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - He rather wished he had never got into the business , and still - scarcely to be resisted , a nice little profit with not much work [involved] , easy money .
  - The apprentice program will [involve] further education on a part-time basis , usually at night , perhaps using some of the same equipment of the high school .
  ```

### 39. wish (verb), `senseval2.d002.s006.t004`

> If I were to ask a sample of American parents , `` Do you [wish] the elementary schools to encourage creativity in your children ? `` the near-unanimous answer would be , `` Yes , of course . ``

- Gold: senso 2; risposta: senso 1; relazione in WordNet: sisters
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | wish.v.01 | hope for; have a wish |
| G | 2 | wish.v.02 | prefer or wish to do something |
|  | 3 | wish.v.03 | make or express a wish |
|  | 4 | wish.v.04 | feel or express a desire or hope concerning the future or fortune of |
|  | 5 | wish.v.05 | order politely; express a wish for |
|  | 6 | wish.v.06 | invoke upon |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: would
  3: -
  4: -
  5: -
  6: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.311 (similarity 0.160, frequency 0.462)
  2: 0.262 (similarity 0.222, frequency 0.302)
  3: 0.156 (similarity 0.189, frequency 0.123)
  4: 0.106 (similarity 0.155, frequency 0.057)
  5: 0.058 (similarity 0.088, frequency 0.028)
  6: 0.102 (similarity 0.176, frequency 0.028)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - For the occasion on which everyone already knows everyone else and the host [wishes] them to meet one or a few honored newcomers , then the `` open house '' system is advantageous because the honored guests are fixed connective points and ...
  - Neither was Henrietta hoydenish like Jo , who frankly [wished] she were a boy and had deliberately shortened her name , which , like Henrietta 's , was the feminine form of a boy 's name .
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - For the occasion on which everyone already knows everyone else and the host [wishes] them to meet one or a few honored newcomers , then the `` open house '' system is advantageous because the honored guests are fixed connective points and ...
  - So suppose somebody only [wished] to frighten her , so she would leave Honotassa !
  ```

### 40. problem (noun), `senseval2.d002.s033.t000`

> Whether they are or are not underpaid is a [problem] of equity ; it is not an educational problem .

- Gold: senso 3; risposta: senso 2; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | problem.n.01 | a state of difficulty that needs to be resolved |
| X | 2 | problem.n.02 | a question raised for consideration or solution |
| G | 3 | trouble.n.01 | a source of difficulty |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.466 (similarity 0.205, frequency 0.727)
  2: 0.257 (similarity 0.328, frequency 0.187)
  3: 0.186 (similarity 0.286, frequency 0.086)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - `` Not your [problem] , of course , unless Johnston and the murderer are one and the same '' .
  - Admiralty law , the law merchant , and the host of [problems] which arise in private litigation because of some contact with a foreign country were all severed from the older Law of Nations and made dependent on the several national laws .
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - The design of orthographies has received much less attention from linguists than the [problem] deserves .
  - In the process , he develops some very significant observations about [problems] of a sort that are often difficult .
  ```

### 41. seem (verb), `senseval2.d002.s046.t004`

> A comprehensive development policy for governors over 30 would [seem] to be a more pressing need .

- Gold: senso 4; risposta: senso 2; relazione in WordNet: parent-child
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | look.v.02 | give a certain impression or have a certain outward aspect |
| X | 2 | appear.v.04 | seem to be true, probable, or apparent |
|  | 3 | seem.v.03 | appear to exist |
| G | 4 | seem.v.04 | appear to one's own mind or opinion |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.553 (similarity 0.231, frequency 0.875)
  2: 0.162 (similarity 0.202, frequency 0.122)
  3: 0.022 (similarity 0.042, frequency 0.001)
  4: 0.090 (similarity 0.178, frequency 0.001)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - The sequence of events leading to his important discovery still remains ambiguous but it [seems] that one of the advanced students at the university related that the first direct event that led to the publication of Oersted 's discovery occurred ...
  - Next to the old problem of the slowness of decision making , network structure [seems] to be paramount , and without monitoring no network has value .
  ```
- **semcor_examples**(sense=4)

  ```
  No SemCor sentence is annotated with sense 4.
  ```

### 42. system (noun), `senseval2.d002.s058.t002`

> New York is in the process of trying to disengage itself from a 20-year-old commitment to this [system] of school governance , even as Chicago and other cities are moving to institute it .

- Gold: senso 2; risposta: senso 4; relazione in WordNet: unrelated
- Risposta veloce: 4; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | system.n.01 | instrumentality that combines interrelated interacting artifacts designed to work as a coherent entity |
| G | 2 | system.n.02 | a group of independent but interrelated elements comprising a unified whole |
|  | 3 | system.n.03 | (physical chemistry) a sample of matter in which substances in different phases are in equilibrium |
| X | 4 | system.n.04 | a complex of methods or rules governing behavior |
|  | 5 | arrangement.n.03 | an organized structure for arranging or classifying |
|  | 6 | system.n.06 | a group of physiologically or anatomically related organs or parts |
|  | 7 | system.n.07 | a procedure or process for obtaining an objective |
|  | 8 | system.n.08 | the living body considered as made up of interdependent components forming a unified whole |
|  | 9 | organization.n.05 | an ordered manner; orderliness by virtue of being methodical and well organized |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: new
  2: -
  3: -
  4: -
  5: try
  6: -
  7: process
  8: -
  9: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.285 (similarity 0.206, frequency 0.364)
  2: 0.256 (similarity 0.313, frequency 0.198)
  3: 0.144 (similarity 0.164, frequency 0.124)
  4: 0.273 (similarity 0.455, frequency 0.091)
  5: 0.191 (similarity 0.307, frequency 0.074)
  6: 0.110 (similarity 0.153, frequency 0.066)
  7: 0.136 (similarity 0.213, frequency 0.058)
  8: 0.069 (similarity 0.121, frequency 0.017)
  9: 0.120 (similarity 0.232, frequency 0.008)
  ```
- **semcor_examples**(sense=4)

  ```
  SemCor sentences with sense 4:
  - International law had to fit the conditions of Europe , and nothing that could not fit this [system] , or the interests of the great European nations collectively , could possibly emerge as law in any meaningful sense .
  - ... expressed in the Monroe Doctrine , itself from the outset related to European politics and long dependent upon the `` balance of power '' [system] in Europe ) was necessary in order to preserve both common economic values and the European `` balance '' itself ...
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - Consider adopting a [system] of holidays in which time off is granted with an eye to minimum inconvenience to the operation of the plant .
  - In municipal [systems] we tend to view what is called positivism as fundamentally a movement to democratize policy by increasing the power of parliament - the elected representatives - at the expense of the more conservative judiciary .
  ```

### 43. say (verb), `senseval3.d000.s064.t001`

> `` It 's my line of work `` , he [said]

- Gold: senso 8; risposta: senso 1; relazione in WordNet: sisters
- Risposta veloce: 8; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | state.v.01 | express in words |
|  | 2 | allege.v.01 | report or maintain |
|  | 3 | suppose.v.01 | express a supposition |
|  | 4 | read.v.02 | have or contain a certain wording or form |
|  | 5 | order.v.01 | give instructions to or direct somebody to do something with authority |
|  | 6 | pronounce.v.01 | speak, pronounce, or utter in a certain way |
|  | 7 | say.v.07 | communicate or express nonverbally |
| G | 8 | say.v.08 | utter aloud |
|  | 9 | say.v.09 | state as one's opinion or judgement; declare |
|  | 10 | say.v.10 | recite or repeat a fixed text |
|  | 11 | say.v.11 | indicate |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  11: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.522 (similarity 0.189, frequency 0.855)
  2: 0.120 (similarity 0.124, frequency 0.117)
  3: 0.070 (similarity 0.126, frequency 0.014)
  4: 0.077 (similarity 0.149, frequency 0.004)
  5: 0.078 (similarity 0.151, frequency 0.004)
  6: 0.125 (similarity 0.249, frequency 0.002)
  7: 0.051 (similarity 0.101, frequency 0.001)
  8: 0.099 (similarity 0.198, frequency 0.001)
  9: 0.091 (similarity 0.181, frequency 0.000)
  10: 0.103 (similarity 0.205, frequency 0.000)
  11: 0.060 (similarity 0.120, frequency 0.000)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - `` That damn door '' , [said] the police chief .
  - He scooped up the receiver and [said] , `` Police chief '' , into the mouthpiece , and then , `` Oh yes , Mr. Benson .
  ```

### 44. time (noun), `senseval3.d000.s068.t000`

> Some [time] before midnight he returned to his apartment and hit the sack , putting the whole incident out of mind before he fell asleep .

- Gold: senso 1; risposta: senso 3; relazione in WordNet: unrelated
- Risposta veloce: 3; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | time.n.01 | an instance or single occasion for some event |
|  | 2 | time.n.02 | a period of time considered as a resource under your control and sufficient to accomplish something |
| X | 3 | time.n.03 | an indefinite period (usually marked by specific attributes or activities) |
|  | 4 | time.n.04 | a suitable moment |
|  | 5 | time.n.05 | the continuum of experience in which events pass from the future through the present to the past |
|  | 6 | time.n.06 | a person's experience on a particular occasion |
|  | 7 | clock_time.n.01 | a reading of a point in time as given by a clock |
|  | 8 | fourth_dimension.n.01 | the fourth coordinate that is required (along with three spatial dimensions) to specify a physical event |
|  | 9 | meter.n.04 | rhythm as given by division into parts of equal duration |
|  | 10 | prison_term.n.01 | the period of time a prisoner is imprisoned |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.226 (similarity 0.089, frequency 0.364)
  2: 0.143 (similarity 0.020, frequency 0.266)
  3: 0.194 (similarity 0.199, frequency 0.190)
  4: 0.064 (similarity 0.056, frequency 0.073)
  5: 0.135 (similarity 0.208, frequency 0.061)
  6: 0.122 (similarity 0.225, frequency 0.018)
  7: 0.099 (similarity 0.185, frequency 0.013)
  8: 0.055 (similarity 0.101, frequency 0.010)
  9: 0.079 (similarity 0.154, frequency 0.003)
  10: 0.052 (similarity 0.102, frequency 0.002)
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - Make sure you have minimum age and [time] on the job requirements tied into your pension plan .
  - Whereas the eighteenth century had been a [time] in which man sought justice , the nineteenth and twentieth have been centuries in which men are satisfied with law .
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - Are you carefully policing wash-up [time] and rest periods to be certain that all other time is productive ?
  - Are you carefully policing wash-up time and rest periods to be certain that all other [time] is productive ?
  ```

### 45. deliberate (adj), `senseval3.d000.s084.t003`

> He muttered something about how terrible it was , and walked with [deliberate] slowness to the elevator .

- Gold: senso 1; risposta: senso 2; relazione in WordNet: same-supersense
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 2; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | deliberate.s.01 | carefully thought out in advance |
| X | 2 | careful.s.02 | unhurried and with care and dignity |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: walk
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.348 (similarity 0.196, frequency 0.500)
  2: 0.357 (similarity 0.215, frequency 0.500)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - ... , and I asked them if they could name instances where the general mores had been radically changed with `` [deliberate] speed , majestic instancy '' ( Francis Thompson 's words for the Hound of Heaven 's pursuit ) by judicial ...
  - Communist political warfare , we must remember , is waged insidiously and in [deliberate] stages .
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - ... is the primary purpose for which marriage exists , namely , the continuance of the race through the gift and heritage of children ; the other is the paramount importance in married life of [deliberate] and thoughtful self-control '' .
  - Mark held the wheel loosely , but his fingers curved around it in a purposeful way and the [deliberate] set of his body spoke plainly of the figure he 'd make in the years to come .
  ```

### 46. job (noun), `senseval3.d000.s135.t002`

> That 's why I -- why I do a free [job] now and then .

- Gold: senso 13; risposta: senso 2; relazione in WordNet: same-supersense
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | occupation.n.01 | the principal activity in your life that you do to earn money |
| X | 2 | job.n.02 | a specific piece of work required to be done as a duty or for a specific fee |
|  | 3 | job.n.03 | a workplace; as in the expression |
|  | 4 | job.n.04 | an object worked on; a result produced by working |
|  | 5 | job.n.05 | the responsibility to do something |
|  | 6 | job.n.06 | the performance of a piece of work |
|  | 7 | job.n.07 | a damaging piece of work |
|  | 8 | problem.n.01 | a state of difficulty that needs to be resolved |
|  | 9 | job.n.09 | a Jewish hero in the Old Testament who maintained his faith in God in spite of afflictions that tested him |
|  | 10 | job.n.10 | any long-suffering person who withstands affliction without despairing |
|  | 11 | job.n.11 | (computer science) a program application that may consist of several steps but is a single logical unit |
|  | 12 | job.n.12 | a book in the Old Testament containing Job's pleas to God about his afflictions and God's reply |
| G | 13 | caper.n.03 | a crime (especially a robbery) |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  11: -
  12: -
  13: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.334 (similarity 0.101, frequency 0.566)
  2: 0.247 (similarity 0.221, frequency 0.272)
  3: 0.077 (similarity 0.116, frequency 0.037)
  4: 0.081 (similarity 0.141, frequency 0.022)
  5: 0.089 (similarity 0.156, frequency 0.022)
  6: 0.087 (similarity 0.153, frequency 0.022)
  7: 0.055 (similarity 0.095, frequency 0.015)
  8: 0.069 (similarity 0.130, frequency 0.007)
  9: 0.097 (similarity 0.187, frequency 0.007)
  10: 0.096 (similarity 0.186, frequency 0.007)
  11: 0.025 (similarity 0.042, frequency 0.007)
  12: 0.096 (similarity 0.185, frequency 0.007)
  13: 0.062 (similarity 0.117, frequency 0.007)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - Are there possibilities of having cafeteria help work part-time on custodial or other [jobs] ?
  - However , when there 's a [job] to be done , I 'm a monstrosity of grim determination , I like to think .
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - Would early retirement of non-productive , disabled employees reduce the number of make-work [jobs] ?
  - Do you rigidly distinguish between [job] - and non job connected health problems and avoid treating the latter ?
  ```

### 47. line (noun), `senseval3.d000.s137.t005`

> Haney felt a twinge of annoyance when he heard the now familiar [line] again .

- Gold: senso 8; risposta: senso 27; relazione in WordNet: unrelated
- Risposta veloce: 27; voto MFS: 2; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | line.n.01 | a formation of people or things one beside another |
|  | 2 | line.n.02 | a mark that is long relative to its width |
|  | 3 | line.n.03 | a formation of people or things one behind another |
|  | 4 | line.n.04 | a length (straight or curved) without breadth or thickness; the trace of a moving point |
|  | 5 | line.n.05 | text consisting of a row of words written across a page or computer screen |
|  | 6 | line.n.06 | a single frequency (or very narrow band) of radiation in a spectrum |
|  | 7 | line.n.07 | a fortified position (especially one marking the most forward position of troops) |
| G | 8 | argumentation.n.02 | a course of reasoning aimed at demonstrating a truth or falsehood; the methodical process of logical reasoning |
|  | 9 | cable.n.02 | a conductor for transmitting electrical or optical signals or electric power |
|  | 10 | course.n.02 | a connected series of events or actions or developments |
|  | 11 | line.n.11 | a spatial location defined by a real or imaginary unidimensional extent |
|  | 12 | wrinkle.n.01 | a slight depression in the smoothness of a surface |
|  | 13 | pipeline.n.02 | a pipe used to transport liquids or gases |
|  | 14 | line.n.14 | the road consisting of railroad track and roadbed |
|  | 15 | telephone_line.n.02 | a telephone connection |
|  | 16 | line.n.16 | acting in conformity |
|  | 17 | lineage.n.01 | the descendants of one individual |
|  | 18 | line.n.18 | something (as a cord or rope) that is long and thin and flexible |
|  | 19 | occupation.n.01 | the principal activity in your life that you do to earn money |
|  | 20 | line.n.20 | in games or sports; a mark indicating positions or bounds of the playing area |
|  | 21 | channel.n.05 | (often plural) a means of communication or access |
|  | 22 | line.n.22 | a particular kind of product or merchandise |
|  | 23 | line.n.23 | a commercial organization serving as a common carrier |
|  | 24 | agate_line.n.01 | space for one line of print (one column wide and 1/14 inch deep) used to measure advertising |
|  | 25 | credit_line.n.01 | the maximum credit that a customer is allowed |
|  | 26 | tune.n.01 | a succession of notes forming a distinctive sequence |
| X | 27 | line.n.27 | persuasive but insincere talk that is usually intended to deceive or impress |
|  | 28 | note.n.02 | a short personal letter |
|  | 29 | line.n.29 | a conceptual separation or distinction |
|  | 30 | production_line.n.01 | mechanical system in a factory whereby an article is conveyed through sites at which successive operations are performed on it |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  11: -
  12: -
  13: -
  14: -
  15: -
  16: -
  17: -
  18: -
  19: -
  20: -
  21: -
  22: -
  23: -
  24: -
  25: -
  26: -
  27: -
  28: -
  29: -
  30: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.235 (similarity 0.235, frequency 0.234)
  2: 0.154 (similarity 0.213, frequency 0.095)
  3: 0.148 (similarity 0.223, frequency 0.072)
  4: 0.117 (similarity 0.171, frequency 0.063)
  5: 0.108 (similarity 0.163, frequency 0.054)
  6: 0.117 (similarity 0.185, frequency 0.050)
  7: 0.077 (similarity 0.105, frequency 0.050)
  8: 0.094 (similarity 0.138, frequency 0.050)
  9: 0.117 (similarity 0.188, frequency 0.045)
  10: 0.097 (similarity 0.154, frequency 0.041)
  11: 0.156 (similarity 0.281, frequency 0.032)
  12: 0.136 (similarity 0.245, frequency 0.027)
  13: 0.086 (similarity 0.149, frequency 0.023)
  14: 0.094 (similarity 0.166, frequency 0.023)
  15: 0.069 (similarity 0.120, frequency 0.018)
  16: 0.079 (similarity 0.139, frequency 0.018)
  17: 0.070 (similarity 0.126, frequency 0.014)
  18: 0.149 (similarity 0.284, frequency 0.014)
  19: 0.061 (similarity 0.109, frequency 0.014)
  20: 0.120 (similarity 0.232, frequency 0.009)
  21: 0.091 (similarity 0.173, frequency 0.009)
  22: 0.066 (similarity 0.123, frequency 0.009)
  23: 0.070 (similarity 0.131, frequency 0.009)
  24: 0.079 (similarity 0.154, frequency 0.005)
  25: 0.041 (similarity 0.077, frequency 0.005)
  26: 0.127 (similarity 0.249, frequency 0.005)
  27: 0.069 (similarity 0.134, frequency 0.005)
  28: 0.043 (similarity 0.082, frequency 0.005)
  29: 0.067 (similarity 0.129, frequency 0.005)
  30: 0.056 (similarity 0.107, frequency 0.005)
  ```
- **semcor_examples**(sense=5)

  ```
  SemCor sentences with sense 5:
  - In this final [line] , we have the key to his nature .
  - A Michigan soldier wrote his brother : `` I am well at present with the exception I have got the Dyerear and I hope thease few [lines] find you the same '' .
  ```
- **semcor_examples**(sense=27)

  ```
  No SemCor sentence is annotated with sense 27.
  ```

### 48. hand (noun), `senseval3.d001.s026.t008`

> Potential candidates may be discouraged from running less by the congressional salary than by the prospect of defeat at the [hands] of a Democratic opponent .

- Gold: senso 4; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 7; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | hand.n.01 | the (prehensile) extremity of the superior limb |
|  | 2 | hired_hand.n.01 | a hired laborer on a farm or ranch |
|  | 3 | handwriting.n.01 | something written by hand |
| G | 4 | hand.n.04 | ability |
|  | 5 | hand.n.05 | a position given by its location to the side of an object |
|  | 6 | hand.n.06 | the cards held in a card game by a given player at any given time |
|  | 7 | hand.n.07 | one of two sides of an issue |
|  | 8 | hand.n.08 | a rotating pointer on the face of a timepiece |
|  | 9 | hand.n.09 | a unit of length equal to 4 inches; used in measuring horses |
|  | 10 | hand.n.10 | a member of the crew of a ship |
|  | 11 | bridge_player.n.01 | a card player in a game of bridge |
|  | 12 | hand.n.12 | a round of applause to signify approval |
|  | 13 | hand.n.13 | terminal part of the forelimb in certain vertebrates (e.g. apes or kangaroos); - Springfield (Mass.) Union |
|  | 14 | hand.n.14 | physical assistance |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  11: -
  12: -
  13: -
  14: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.519 (similarity 0.161, frequency 0.878)
  2: 0.074 (similarity 0.124, frequency 0.024)
  3: 0.064 (similarity 0.108, frequency 0.020)
  4: 0.096 (similarity 0.176, frequency 0.016)
  5: 0.092 (similarity 0.173, frequency 0.012)
  6: 0.066 (similarity 0.123, frequency 0.008)
  7: 0.068 (similarity 0.128, frequency 0.008)
  8: 0.092 (similarity 0.177, frequency 0.008)
  9: 0.092 (similarity 0.179, frequency 0.004)
  10: 0.014 (similarity 0.025, frequency 0.004)
  11: 0.043 (similarity 0.083, frequency 0.004)
  12: 0.122 (similarity 0.239, frequency 0.004)
  13: 0.073 (similarity 0.141, frequency 0.004)
  14: 0.104 (similarity 0.204, frequency 0.004)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - With his free [hand] he pulled a pad and pencil toward him and began to make notes as he listened , saying , `` Uh-huh '' and `` I see '' at intervals .
  - [Hands] on Bible , seaman Lodley and carpenter Staffe swore that Juet had tried to persuade them to keep muskets and swords in their cabins .
  ```
- **related_senses**(sense=1)

  ```
  Sense 1:
  synonyms: manus, mitt, paw
  more general: extremity (that part of a limb that is farthest from the torso)
  more specific: fist, hooks, left, right
  ```

### 49. link (verb), `senseval3.d002.s002.t007`

> Hundreds of Californians made their way to their computers after the quake , and checked in with each other on electronic bulletin boards , which [link] computers CB-radio-style , via phone lines .

- Gold: senso 3; risposta: senso 2; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | associate.v.01 | make a logical or causal connection |
| X | 2 | connect.v.01 | connect, fasten, or put together two or more pieces |
| G | 3 | connect.v.03 | be or become joined or united or linked |
|  | 4 | yoke.v.02 | link with or as with a yoke |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: make
  2: -
  3: -
  4: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.388 (similarity 0.095, frequency 0.682)
  2: 0.225 (similarity 0.267, frequency 0.182)
  3: 0.109 (similarity 0.126, frequency 0.091)
  4: 0.147 (similarity 0.249, frequency 0.045)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - ... cell * * f is an information cell , it and any information cells in the Y-region that have been [linked] to * * f each contain an address in the W-region where a potentially matching form is stored .
  - Telephones , Teletypes , several kinds of radio systems and , in some cases , television , [link] all vital points .
  ```

### 50. sound (noun), `senseval3.d002.s097.t006`

> I got home , let the dogs into the house and noticed some [sounds] above my head , as if someone were walking on the roof , or upstairs .

- Gold: senso 2; risposta: senso 1; relazione in WordNet: unrelated
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 4; strada: agent (answered)

| | Senso | Synset | Definizione |
|---|---|---|---|
| X | 1 | sound.n.01 | the particular auditory effect produced by a given cause |
| G | 2 | sound.n.02 | the subjective sensation of hearing something |
|  | 3 | sound.n.03 | mechanical vibrations transmitted by an elastic medium |
|  | 4 | sound.n.04 | the sudden occurrence of an audible event |
|  | 5 | audio.n.01 | the audible part of a transmitted signal |
|  | 6 | phone.n.02 | (phonetics) an individual sound unit of speech without concern as to whether or not it is a phoneme of some language |
|  | 7 | strait.n.01 | a narrow channel of the sea joining two larger bodies of water |
|  | 8 | sound.n.08 | a large ocean inlet or deep bay |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: roof
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.325 (similarity 0.234, frequency 0.416)
  2: 0.214 (similarity 0.237, frequency 0.191)
  3: 0.203 (similarity 0.270, frequency 0.135)
  4: 0.332 (similarity 0.529, frequency 0.135)
  5: 0.195 (similarity 0.312, frequency 0.079)
  6: 0.114 (similarity 0.205, frequency 0.022)
  7: 0.180 (similarity 0.348, frequency 0.011)
  8: 0.210 (similarity 0.409, frequency 0.011)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - The commands are specified by the military regulations ; are few in number , briefly worded , all different in [sound] ; and are combinable into sequences which permit any marching maneuver that could be desired on a parade ground .
  - It was filled with dust and wind and [sound] and violence .
  ```
- **semcor_examples**(sense=4)

  ```
  SemCor sentences with sense 4:
  - Every slight [sound] that rose against that pressure fell away again , crushed beneath it .
  - The coyote was calling again , and he hoped that this time there would be no other [sounds] to interrupt it .
  ```

## Ripiego dopo un ciclo tagliato o non valido

### 51. consider (verb), `semeval2007.d000.s025.t001`

> There is no sign that you bothered to [consider] the inverse of your logic : namely , that mental illness and substance abuse might be to some degree consequences rather than causes of homelessness .

- Gold: senso 2; risposta: senso 5; relazione in WordNet: unrelated
- Risposta veloce: 5; voto MFS: 1; voto Lesk+emb: 1; strada: fallback (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | see.v.05 | deem to be |
| G | 2 | study.v.03 | give careful consideration to |
|  | 3 | consider.v.03 | take into consideration for exemplifying purposes |
|  | 4 | consider.v.04 | show consideration for; take into account |
| X | 5 | consider.v.05 | think about carefully; weigh |
|  | 6 | think.v.01 | judge or regard; look upon; judge |
|  | 7 | regard.v.02 | look at attentively |
|  | 8 | view.v.02 | look at carefully; study mentally |
|  | 9 | consider.v.09 | regard or treat with consideration, respect, and esteem |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.320 (similarity 0.205, frequency 0.435)
  2: 0.143 (similarity 0.077, frequency 0.210)
  3: 0.126 (similarity 0.098, frequency 0.153)
  4: 0.068 (similarity 0.022, frequency 0.113)
  5: 0.076 (similarity 0.087, frequency 0.065)
  6: 0.114 (similarity 0.215, frequency 0.012)
  7: 0.058 (similarity 0.112, frequency 0.004)
  8: 0.134 (similarity 0.264, frequency 0.004)
  9: 0.062 (similarity 0.119, frequency 0.004)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - We fail to see how such procedure resulted in any prejudice to petitioner 's contention , which was [considered] by the appeal board and denied by it .
  - Not once , in the time that he had known her , had he ever [considered] the possibility , not once , not for one one-thousandth of a second , of her infidelity .
  ```
- **semcor_examples**(sense=5)

  ```
  SemCor sentences with sense 5:
  - Can you [consider] restricting any additional employee benefits to those paid for by profit-sharing money , such as was done in the union contract recently signed by American Motors Corporation ?
  - Her impact in the ZING commercials had led to her being [considered] for an excellent part in an upcoming TV series , Underwater Western Eye , a documentary type show to be sponsored by Oatnut Grits .
  ```

### 52. get_out (verb), `semeval2007.d002.s049.t006`

> Back in the chase car , we drove around some more , got stuck in a ditch , enlisted the aid of a local farmer to [get out] the trailer hitch and pull us out of the ditch .

- Gold: senso 2; risposta: senso 5; relazione in WordNet: unrelated
- Risposta veloce: 5; voto MFS: 1; voto Lesk+emb: 1; strada: fallback (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | exit.v.01 | move out of or depart from |
| G | 2 | bring_out.v.07 | take out of a container or enclosed space |
|  | 3 | pull_out.v.01 | move out or away |
|  | 4 | get_out.v.04 | express with difficulty |
| X | 5 | draw.v.05 | bring, take, or pull out of a container or from under a cover |
|  | 6 | break.v.46 | be released or become known; of news |
|  | 7 | get_off.v.05 | escape potentially unpleasant consequences; get away with a forbidden action |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: get
  3: -
  4: get
  5: -
  6: -
  7: get
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.447 (similarity 0.279, frequency 0.615)
  2: 0.236 (similarity 0.280, frequency 0.192)
  3: 0.095 (similarity 0.113, frequency 0.077)
  4: 0.084 (similarity 0.111, frequency 0.058)
  5: 0.182 (similarity 0.345, frequency 0.019)
  6: 0.062 (similarity 0.105, frequency 0.019)
  7: 0.110 (similarity 0.201, frequency 0.019)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - To [get] it out into the daylight 's glow Is my life 's aim both first and last , the whole .
  - After he 'd [got out] fresh liver for Bast , he paused to look at her crouched daintily over her dish .
  ```
- **semcor_examples**(sense=5)

  ```
  No SemCor sentence is annotated with sense 5.
  ```

### 53. question (noun), `semeval2013.d005.s011.t004`

> For decades , appeals courts have recognized that coverage of notorious cases can raise [questions] about a trial 's fairness .

- Gold: senso 2; risposta: senso 4; relazione in WordNet: unrelated
- Risposta veloce: 4; voto MFS: 1; voto Lesk+emb: 1; strada: no-evidence (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | question.n.01 | an instance of questioning |
| G | 2 | question.n.02 | the subject matter at issue |
|  | 3 | question.n.03 | a sentence of inquiry that asks for a reply |
| X | 4 | doubt.n.02 | uncertainty about the truth or factuality or existence of something |
|  | 5 | motion.n.05 | a formal proposal for action made to a deliberative assembly for discussion and vote |
|  | 6 | question.n.06 | an informal reference to a marriage proposal |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.371 (similarity 0.210, frequency 0.532)
  2: 0.315 (similarity 0.299, frequency 0.331)
  3: 0.129 (similarity 0.194, frequency 0.065)
  4: 0.096 (similarity 0.133, frequency 0.058)
  5: 0.078 (similarity 0.149, frequency 0.006)
  6: 0.066 (similarity 0.125, frequency 0.006)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - These [questions] have remained one of the great sea mysteries of all time .
  - From Go ^ ttingen ( 1801 ) where he stayed for 10 days , he wrote , `` The first [question] asked everywhere is about galvanism .
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - But in such an important [question] , we would be satisfied if the judgment were that the principal objection to the identity of forces which produce electricity and magnetism were only a difficulty , and not a thing which is ...
  - We granted certiorari in view of the importance of the [questions] in the administration of the Act .
  ```

### 54. make (verb), `semeval2015.d001.s015.t002`

> Powers are one way to [make] roots too .

- Gold: senso 16; risposta: senso 5; relazione in WordNet: same-supersense
- Risposta veloce: 5; voto MFS: 1; voto Lesk+emb: 3; strada: fallback (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | make.v.01 | engage in |
|  | 2 | make.v.02 | give certain properties to something |
|  | 3 | make.v.03 | make or cause to be or to become |
|  | 4 | induce.v.02 | cause to do; cause to act in a specified manner |
| X | 5 | cause.v.01 | give rise to; cause to happen or occur, not always intentionally |
|  | 6 | produce.v.02 | create or manufacture a man-made product |
|  | 7 | draw.v.04 | make, formulate, or derive in the mind |
|  | 8 | make.v.08 | compel or make somebody or something to act in a certain way |
|  | 9 | create.v.05 | create by artistic means |
|  | 10 | gain.v.08 | earn on some commercial or business transaction; earn as salary or wages |
|  | 11 | do.v.08 | create or design, often in a certain way |
|  | 12 | form.v.02 | to compose or represent: |
|  | 13 | reach.v.07 | reach a goal, e.g., |
|  | 14 | make.v.14 | be or be capable of being changed or made into |
|  | 15 | make.v.15 | make by shaping or bringing together constituents |
| G | 16 | make.v.16 | perform or carry out |
|  | 17 | construct.v.01 | make by combining materials and parts |
|  | 18 | make.v.18 | change from one form into another |
|  | 19 | make.v.19 | act in a certain way so as to acquire |
|  | 20 | name.v.03 | charge with a function; charge to be |
|  | 21 | have.v.17 | achieve a point or goal |
|  | 22 | reach.v.01 | reach a destination, either real or abstract |
|  | 23 | lay_down.v.01 | institute, enact, or establish |
|  | 24 | make.v.24 | carry out or commit |
|  | 25 | make.v.25 | form by assembling individuals or constituents |
|  | 26 | hold.v.03 | organize or be responsible for |
|  | 27 | make.v.27 | put in order or neaten |
|  | 28 | take.v.27 | head into a specified direction |
|  | 29 | stool.v.04 | have a bowel movement |
|  | 30 | make.v.30 | undergo fabrication or creation |
|  | 31 | make.v.31 | be suitable for |
|  | 32 | make.v.32 | add up to |
|  | 33 | make.v.33 | amount to |
|  | 34 | make.v.34 | constitute the essence of |
|  | 35 | make.v.35 | appear to begin an activity |
|  | 36 | make.v.36 | proceed along a path |
|  | 37 | make.v.37 | reach in time |
|  | 38 | make.v.38 | gather and light the materials for |
|  | 39 | cook.v.02 | prepare for eating by applying heat |
|  | 40 | seduce.v.01 | induce to have sex |
|  | 41 | make.v.41 | assure the success of |
|  | 42 | make.v.42 | represent fictitiously, as in a play, or pretend to be or act like |
|  | 43 | make.v.43 | consider as being |
|  | 44 | make.v.44 | calculate as being |
|  | 45 | make.v.45 | cause to be enjoyable or pleasurable |
|  | 46 | make.v.46 | favor the development of |
|  | 47 | make.v.47 | develop into |
|  | 48 | make.v.48 | behave in a certain way |
|  | 49 | make.v.49 | eliminate urine |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: way
  9: -
  10: -
  11: way
  12: -
  13: -
  14: -
  15: -
  16: -
  17: -
  18: -
  19: way
  20: -
  21: -
  22: -
  23: -
  24: -
  25: -
  26: -
  27: -
  28: -
  29: -
  30: -
  31: -
  32: -
  33: -
  34: -
  35: -
  36: way
  37: -
  38: -
  39: -
  40: -
  41: -
  42: -
  43: -
  44: -
  45: -
  46: -
  47: -
  48: way
  49: -
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - These factors can [make] the difference between waste and efficiency in any benefit program .
  - With his free hand he pulled a pad and pencil toward him and began to [make] notes as he listened , saying , `` Uh-huh '' and `` I see '' at intervals .
  ```
- **semcor_examples**(sense=5)

  ```
  SemCor sentences with sense 5:
  - It was with the assistance of one of the members of this expedition , Lauritz Esmarch , that Oersted succeeded in producing light by creating an electric discharge in mercury vapor through which an electric current was [made] to flow .
  - But I suspect that the old Roman was referring to change [made] under military occupation - the sort of change which Tacitus was talking about when he said , `` They make a desert , and call it peace '' ( ...
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.218 (similarity 0.129, frequency 0.306)
  2: 0.251 (similarity 0.225, frequency 0.277)
  3: 0.289 (similarity 0.430, frequency 0.147)
  4: 0.119 (similarity 0.187, frequency 0.052)
  5: 0.082 (similarity 0.117, frequency 0.048)
  6: 0.247 (similarity 0.461, frequency 0.032)
  7: 0.108 (similarity 0.195, frequency 0.020)
  8: 0.050 (similarity 0.090, frequency 0.011)
  9: 0.152 (similarity 0.293, frequency 0.010)
  10: 0.045 (similarity 0.080, frequency 0.009)
  11: 0.142 (similarity 0.276, frequency 0.009)
  12: 0.151 (similarity 0.294, frequency 0.008)
  13: 0.078 (similarity 0.149, frequency 0.008)
  14: 0.056 (similarity 0.104, frequency 0.007)
  15: 0.253 (similarity 0.499, frequency 0.006)
  16: 0.066 (similarity 0.126, frequency 0.005)
  17: 0.158 (similarity 0.313, frequency 0.004)
  18: 0.078 (similarity 0.152, frequency 0.004)
  19: 0.045 (similarity 0.087, frequency 0.004)
  20: 0.155 (similarity 0.306, frequency 0.003)
  21: 0.048 (similarity 0.093, frequency 0.003)
  22: 0.091 (similarity 0.180, frequency 0.003)
  23: 0.058 (similarity 0.113, frequency 0.003)
  24: 0.122 (similarity 0.241, frequency 0.002)
  25: 0.078 (similarity 0.155, frequency 0.002)
  26: 0.022 (similarity 0.043, frequency 0.002)
  27: 0.040 (similarity 0.078, frequency 0.002)
  28: 0.083 (similarity 0.165, frequency 0.001)
  29: 0.087 (similarity 0.172, frequency 0.001)
  30: 0.148 (similarity 0.295, frequency 0.001)
  31: 0.172 (similarity 0.344, frequency 0.001)
  32: 0.168 (similarity 0.336, frequency 0.001)
  33: 0.092 (similarity 0.183, frequency 0.001)
  34: 0.153 (similarity 0.306, frequency 0.001)
  35: 0.040 (similarity 0.079, frequency 0.001)
  36: 0.063 (similarity 0.126, frequency 0.001)
  37: 0.059 (similarity 0.117, frequency 0.001)
  38: 0.092 (similarity 0.183, frequency 0.001)
  39: 0.115 (similarity 0.229, frequency 0.001)
  40: 0.096 (similarity 0.192, frequency 0.001)
  41: -0.016 (similarity -0.033, frequency 0.001)
  42: 0.052 (similarity 0.103, frequency 0.001)
  43: 0.090 (similarity 0.179, frequency 0.001)
  44: 0.123 (similarity 0.245, frequency 0.001)
  45: 0.037 (similarity 0.073, frequency 0.001)
  46: 0.028 (similarity 0.056, frequency 0.001)
  47: 0.027 (similarity 0.052, frequency 0.001)
  48: 0.030 (similarity 0.060, frequency 0.001)
  49: 0.073 (similarity 0.146, frequency 0.001)
  ```

### 55. band (noun), `senseval2.d000.s040.t001`

> An entirely new [band] rings today at Great Torrington , several of whom are members of the congregation .

- Gold: senso 2; risposta: senso 5; relazione in WordNet: sisters
- Risposta veloce: 5; voto MFS: 1; voto Lesk+emb: 2; strada: fallback (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | set.n.05 | an unofficial association of people or groups |
| G | 2 | band.n.02 | instrumentalists not including string players |
|  | 3 | band.n.03 | a stripe or stripes of contrasting color |
|  | 4 | band.n.04 | an adornment consisting of a strip of a contrasting color or material |
| X | 5 | dance_band.n.01 | a group of musicians playing popular music for dancing |
|  | 6 | band.n.06 | a range of frequencies between two limits |
|  | 7 | band.n.07 | a thin flat strip of flexible material that is worn around the body or one of the limbs (especially to decorate the body) |
|  | 8 | isthmus.n.02 | a cord-like tissue connecting two larger parts of an anatomical structure |
|  | 9 | ring.n.08 | jewelry consisting of a circlet of precious metal (often set with jewels) worn on the finger |
|  | 10 | band.n.10 | a driving belt in machinery |
|  | 11 | band.n.11 | a thin flat strip or loop of flexible material that goes around or over something else, typically to hold it together or as a decoration |
|  | 12 | band.n.12 | a strip of material attached to the leg of a bird to identify it (as in studies of bird migration) |
|  | 13 | band.n.13 | a restraint put around something to hold it together |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: ring
  10: -
  11: -
  12: -
  13: -
  ```
- **sense_frequency**()

  ```
  Annotated occurrences in SemCor (21 in total):
  1: 7
  2: 7
  3: 2
  4: 2
  5: 1
  6: 1
  7: 1
  8: 0
  9: 0
  10: 0
  11: 0
  12: 0
  13: 0
  ```

### 56. accept (verb), `senseval2.d000.s058.t000`

> They are not [accepted] everywhere , however .

- Gold: senso 5; risposta: senso 4; relazione in WordNet: unrelated
- Risposta veloce: 4; voto MFS: 1; voto Lesk+emb: 1; strada: no-evidence (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | accept.v.01 | consider or hold as true |
|  | 2 | accept.v.02 | receive willingly something given or offered |
|  | 3 | accept.v.03 | give an affirmative reply to; respond favorably to |
| X | 4 | accept.v.04 | react favorably to; consider right and proper |
| G | 5 | accept.v.05 | admit into a group or community |
|  | 6 | bear.v.06 | take on as one's own the expenses or debts of another person |
|  | 7 | accept.v.07 | tolerate or accommodate oneself to |
|  | 8 | accept.v.08 | be designed to hold or take |
|  | 9 | accept.v.09 | receive (a report) officially, as from a committee |
|  | 10 | take.v.20 | make use of or accept for some purpose |
|  | 11 | accept.v.11 | be sexually responsive to, used of a female domesticated mammal |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: -
  11: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.232 (similarity 0.182, frequency 0.282)
  2: 0.190 (similarity 0.106, frequency 0.274)
  3: 0.160 (similarity 0.176, frequency 0.145)
  4: 0.087 (similarity 0.069, frequency 0.105)
  5: 0.120 (similarity 0.168, frequency 0.073)
  6: 0.083 (similarity 0.102, frequency 0.065)
  7: 0.042 (similarity 0.061, frequency 0.024)
  8: 0.092 (similarity 0.176, frequency 0.008)
  9: 0.020 (similarity 0.032, frequency 0.008)
  10: 0.062 (similarity 0.116, frequency 0.008)
  11: 0.064 (similarity 0.120, frequency 0.008)
  ```
- **semcor_examples**(sense=4)

  ```
  SemCor sentences with sense 4:
  - Stanley had filled out the return and because , when he was finished , it was close to the lunch hour , he had politely asked Kitti to join him , never expecting her to [accept] .
  - In any case , he refused to [accept] the implications of the analysis , that he needed to be made over .
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - He proposed a fresh theory of alkalis which later was [accepted] in chemical practices .
  - I am not easily persuaded that a rule [accepted] by so many people for so many centuries can be so lightly dismissed .
  ```

### 57. often (adv), `senseval2.d002.s072.t003`

> The latter are modish , trendy , [often] downright silly , and at best insubstantial .

- Gold: senso 1; risposta: senso 3; relazione in WordNet: same-supersense
- Risposta veloce: 3; voto MFS: 1; voto Lesk+emb: 1; strada: no-evidence (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | frequently.r.01 | many times at short intervals |
|  | 2 | much.r.05 | frequently or in great quantities |
| X | 3 | often.r.03 | in many cases or instances |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.503 (similarity 0.031, frequency 0.975)
  2: 0.026 (similarity 0.034, frequency 0.019)
  3: 0.055 (similarity 0.105, frequency 0.006)
  ```
- **semcor_examples**(sense=3)

  ```
  No SemCor sentence is annotated with sense 3.
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - Private international law ( which Americans call the `` conflict of laws '' ) was thus segregated from international law proper , or , as it is [often] called , public international law .
  - After the collapse of that desperate and ill-fated campaign the character of the king degenerated for a time into a futility that was not merely pitiable but [often] ridiculous .
  ```

### 58. recent (adj), `senseval2.d002.s077.t003`

> Study after study -- the most [recent] from the Brookings Institution -- tells us that the best schools are those that are free of outside interference and are governed by a powerful head .

- Gold: senso 1; risposta: senso 2; relazione in WordNet: same-supersense
- Risposta veloce: 2; voto MFS: 1; voto Lesk+emb: 1; strada: no-evidence (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
| G | 1 | recent.s.01 | new |
| X | 2 | late.s.02 | of the immediate past or just previous to the present time |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.433 (similarity 0.078, frequency 0.787)
  2: 0.163 (similarity 0.113, frequency 0.213)
  ```
- **semcor_examples**(sense=1)

  ```
  SemCor sentences with sense 1:
  - `` Fairly [recent] '' , he remarked .
  - ... protection which Congress has afforded to the marriage relationship , the Court today continues in the path charted by the [recent] decision in Wyatt v. United States , 362 U. S. 525 , where the Court held that , under the circumstances ...
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - Another example is the [recent] cancellation of the F-108 , a long range interceptor with a speed three times as great as the speed of sound , which was designed for use against manned bombers in the period of the mid ...
  - The natural and primary aesthetic attitude is to enjoy contemporary art , to despise and dislike the art of the [recent] past , and wholly to ignore everything else '' .
  ```

### 59. clear (adj), `senseval3.d000.s004.t009`

> But his new-found buddy had matched him drink for drink until he lost count , and the man 's eyes were still [clear] .

- Gold: senso 4; risposta: senso 6; relazione in WordNet: same-supersense
- Risposta veloce: 6; voto MFS: 1; voto Lesk+emb: 1; strada: fallback (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | clear.a.01 | readily apparent to the mind |
|  | 2 | clear.s.01 | free from confusion or doubt |
|  | 3 | clear.s.02 | affording free passage or view |
| G | 4 | clear.a.04 | allowing light to pass through |
|  | 5 | clear.s.03 | free from contact or proximity or connection |
| X | 6 | clear.s.04 | characterized by freedom from troubling thoughts (especially guilt) |
|  | 7 | clean.s.02 | (of sound or color) free from anything that dulls or dims |
|  | 8 | clear.s.06 | (especially of a title) free from any encumbrance or limitation that presents a question of fact or law |
|  | 9 | clear.s.07 | clear and distinct to the senses; easily perceptible |
|  | 10 | well-defined.a.02 | accurately stated or described |
|  | 11 | clear.a.11 | free from clouds or mist or haze |
|  | 12 | clean.s.01 | free of restrictions or qualifications |
|  | 13 | clear.s.09 | free from flaw or blemish or impurity |
|  | 14 | clear.s.10 | clear of charges or deductions |
|  | 15 | clear.s.11 | easily deciphered |
|  | 16 | absolved.s.01 | freed from any question of guilt |
|  | 17 | clear.s.13 | characterized by ease and quickness in perceiving |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: eye
  7: -
  8: -
  9: -
  10: -
  11: -
  12: -
  13: -
  14: -
  15: -
  16: -
  17: -
  ```
- **semcor_examples**(sense=6)

  ```
  No SemCor sentence is annotated with sense 6.
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.352 (similarity 0.127, frequency 0.577)
  2: 0.132 (similarity 0.170, frequency 0.093)
  3: 0.079 (similarity 0.086, frequency 0.072)
  4: 0.142 (similarity 0.233, frequency 0.052)
  5: 0.088 (similarity 0.134, frequency 0.041)
  6: 0.082 (similarity 0.144, frequency 0.021)
  7: 0.112 (similarity 0.203, frequency 0.021)
  8: 0.035 (similarity 0.049, frequency 0.021)
  9: 0.028 (similarity 0.036, frequency 0.021)
  10: -0.000 (similarity -0.011, frequency 0.010)
  11: 0.107 (similarity 0.203, frequency 0.010)
  12: 0.038 (similarity 0.066, frequency 0.010)
  13: 0.053 (similarity 0.096, frequency 0.010)
  14: 0.034 (similarity 0.057, frequency 0.010)
  15: 0.022 (similarity 0.033, frequency 0.010)
  16: 0.083 (similarity 0.155, frequency 0.010)
  17: 0.046 (similarity 0.082, frequency 0.010)
  ```
- **related_senses**(sense=6)

  ```
  Sense 6:
  synonyms: -
  more general: -
  more specific: -
  ```

### 60. end (noun), `senseval3.d000.s105.t000`

> Toward the [end] of his fourth hairy highball , while he was moodily making wet rings on the table-top with the bottom of the glass , he became aware that he was not alone .

- Gold: senso 6; risposta: senso 3; relazione in WordNet: unrelated
- Risposta veloce: 3; voto MFS: 1; voto Lesk+emb: 1; strada: fallback (cut)

| | Senso | Synset | Definizione |
|---|---|---|---|
|  | 1 | end.n.01 | either extremity of something that has length |
|  | 2 | end.n.02 | the point in time at which something ends |
| X | 3 | end.n.03 | the concluding parts of an event or occurrence |
|  | 4 | goal.n.01 | the state of affairs that a plan is intended to achieve and that (when achieved) terminates behavior intended to achieve it |
|  | 5 | end.n.05 | a final part or section |
| G | 6 | end.n.06 | a final state |
|  | 7 | end.n.07 | the surface at either extremity of a three-dimensional object |
|  | 8 | end.n.08 | (football) the person who plays at one end of the line of scrimmage |
|  | 9 | end.n.09 | a boundary marking the extremities of something |
|  | 10 | end.n.10 | one of two places from which people are communicating to each other |
|  | 11 | end.n.11 | the part you are expected to play |
|  | 12 | conclusion.n.08 | the last section of a communication |
|  | 13 | end.n.13 | a piece of cloth that is left over after the rest has been used or sold |
|  | 14 | end.n.14 | (American football) a position on the line of scrimmage |

Chiamate ai tool:

- **lesk_overlap**()

  ```
  Words shared by the sentence and the definition/examples of each sense:
  1: -
  2: -
  3: -
  4: -
  5: -
  6: -
  7: -
  8: -
  9: -
  10: ring
  11: -
  12: -
  13: -
  14: -
  ```
- **lesk_emb_scores**()

  ```
  Score = 0.5 similarity(gloss, document) + 0.5 frequency; higher is better:
  1: 0.249 (similarity 0.266, frequency 0.231)
  2: 0.203 (similarity 0.202, frequency 0.205)
  3: 0.136 (similarity 0.118, frequency 0.154)
  4: 0.126 (similarity 0.104, frequency 0.147)
  5: 0.080 (similarity 0.071, frequency 0.090)
  6: 0.062 (similarity 0.078, frequency 0.045)
  7: 0.062 (similarity 0.086, frequency 0.038)
  8: 0.107 (similarity 0.187, frequency 0.026)
  9: 0.101 (similarity 0.182, frequency 0.019)
  10: 0.044 (similarity 0.076, frequency 0.013)
  11: 0.021 (similarity 0.030, frequency 0.013)
  12: 0.123 (similarity 0.239, frequency 0.006)
  13: 0.076 (similarity 0.146, frequency 0.006)
  14: 0.057 (similarity 0.107, frequency 0.006)
  ```
- **semcor_examples**(sense=2)

  ```
  SemCor sentences with sense 2:
  - Near the [end] of his service he wrote that when the war was over he was going to buy two pups , name one of them `` fall-in '' and the other `` close-up '' , and then shoot them both ...
  - ... 1962 to 1967 , inclusive ; ( b ) to finance , for not more than two years beyond the [end] of said period , such grants , contracts , cooperative agreements , and studies as may theretofore have been ...
  ```
- **semcor_examples**(sense=3)

  ```
  SemCor sentences with sense 3:
  - There would be changes made , and Signor Raymond should understand that when the Pope died it was like the [end] of a regime in Rome .
  - At the [end] of the performance , Dave and Max came out into the brilliantly lit foyer among a surge of gowned and tuxedoed first nighters .
  ```

