# New traps of problem 11 (2027-01-02)

283 new traps: 23 hard (a real JEE Advanced question turns on them), 242 easy, 18 stored but not used in a question yet.
In use in all, old and new: **301 different traps** (76 before). The 415 true/false pairs (183 from JEE papers, the rest from the concept book)
are extra, in `knowledge/inorg_statements.json`.

The right products come from the concept book or from JEE papers. The wrong products were written by Claude, and 11 or so by Gemini; no source was looked up
for them. They never change a key. "Luna disagrees": its blind check named another product, so the pipeline drops the question when it meets that reaction.

| Reaction | Right | Tempting wrong | Why | Level | From |
|---|---|---|---|---|---|
| CuO, C, H₂, heating | Cu | Cu₂O | excess reducing agent takes out all the oxygen | hard | concept book |
| S₂O₃²⁻, KMnO₄, neutral or faintly alkaline medium | SO₄²⁻ | S₄O₆²⁻ | iodine stops at tetrathionate, permanganate goes to sulphate | hard | JEE Advanced 2016P1_Q34 |
| ZnCl₂, NaOH, excess alkali | Na₂[Zn(OH)₄] | Zn(OH)₂ | excess alkali dissolves the hydroxide | hard | concept book |
| Fe³⁺, H₂O₂, alkaline medium | Fe²⁺ | FeO₄²⁻ | in alkali H₂O₂ reduces Fe³⁺ | hard | JEE Advanced 2015P1_Q37 |
| Cu₂S, CuSO₄, heating without air | Cu | Cu₂O | the sulphide reduces the copper of the sulphate as well | hard | JEE Advanced 2014P1_Q28 |
| Zn, NaOH, H₂O, excess alkali | Na₂[Zn(OH)₄] | Zn(OH)₂ | excess alkali dissolves the hydroxide | hard | JEE Advanced 2017P2_Q21, 2019P2_Q2 |
| B₂H₆, excess NH₃, high temperature | BN | B₃N₃H₆ | excess ammonia and high temperature go past borazine | hard | JEE Advanced 2022P2_Q11 |
| ClO⁻, warming of the solution | ClO₃⁻ | ClO₂⁻ | hypochlorite disproportionates to chloride and chlorate | hard, Luna disagrees | JEE Advanced 2020P1_Q11 |
| HBF₄, NH₃ | NH₄BF₄ | BN | the acid only takes up ammonia | hard | JEE Advanced 2022P2_Q11 |
| HNO₃, PbS, dilute acid | NO | NO₂ | the dilute acid is reduced to NO | hard, Luna disagrees | JEE Advanced 2022P1_Q12 |
| KIO₄, H₂O₂ | KIO₃ | I₂ | H₂O₂ takes away only one oxygen atom | hard | JEE Advanced 2014P2_Q29 |
| KMnO₄, H₂O₂, H₂SO₄, acid medium | MnSO₄ | MnO₂ | in acid permanganate goes all the way to Mn²⁺ | hard | concept book |
| NH₄NO₃, 200-250°C | N₂O | N₂ | ammonium nitrate gives N₂O, it is the nitrite that gives N₂ | hard | concept book |
| Na[Al(OH)₄], passing CO₂ | Al(OH)₃ | Al₂(CO₃)₃ | CO₂ only lowers the pH: aluminium carbonate does not form | hard | concept book |
| Na₂S₂O₃, I₂, aqueous | Na₂S₄O₆ | Na₂SO₄ | iodine takes thiosulphate only to tetrathionate | hard | concept book |
| XeO₃, NaOH, alkaline solution | Na[HXeO₄] | Na₂XeO₄ | xenate forms as HXeO₄⁻ | hard | concept book |
| AgNO₃, Na₂S₂O₃, excess, clear solution | Na₃[Ag(S₂O₃)₂] | Ag₂S₂O₃ | excess thiosulphate dissolves the precipitate | hard | JEE Advanced 2016P2_Q23 |
| AgNO₃, dilute NaOH | Ag₂O | AgOH | silver hydroxide loses water at once | hard | JEE Advanced 2021P1_Q16 |
| Ag₂S₂O₃, H₂O, left standing | Ag₂S | Ag₂O | the thiosulphate itself hands over a sulphur atom | hard | JEE Advanced 2016P2_Q23 |
| FeSO₄, K₄[Fe(CN)₆], complete absence of air | K₂Fe[Fe(CN)₆] | Fe₄[Fe(CN)₆]₃ | without air no Fe³⁺ forms | hard | JEE Advanced 2021P2_Q15 |
| Na₂[Fe(CN)₅(NO)], Na₂S, alkaline solution | Na₄[Fe(CN)₅(NOS)] | Na₃[Fe(CN)₅S] | sulphide binds to the NO ligand and replaces none | hard | JEE Advanced 2025P2_Q1 |
| PbCl₂, conc. HCl, excess acid | [PbCl₄]²⁻ | [PbCl₆]²⁻ | lead stays +2 and takes up two chloride ions | hard | JEE Advanced 2022P2_Q17 |
| Na₂O₂, H₂O, ice-cold | H₂O₂ | O₂ | in the cold the peroxide ion only takes up protons | hard, Luna disagrees | JEE Advanced 2020P1_Q2 |
| (NH₄)₂Cr₂O₇, heating | N₂ | NH₃ | dichromate oxidises the ammonium ion | easy | JEE Main 2020 2Sep-M Q5 |
| Ag, HCl, presence of O₂ | AgCl | Ag₂O | oxygen only helps the acid: the silver ends as the insoluble chloride | easy | concept book |
| Ag, HNO₃ (conc.), dissolution | AgNO₃ | AgNO₂ | silver takes up nitrate ions, and NO₂ is the gas | easy | concept book |
| Ag, KCN, O₂, aerated cyanide solution | K[Ag(CN)₂] | AgCN | excess cyanide dissolves AgCN as the complex | easy | concept book |
| AgCl, Na₂CO₃, fusion | Ag | Ag₂CO₃ | silver carbonate falls apart to the metal at the temperature of fusion | easy | concept book |
| AgNO₃, X⁻ (Cl⁻, Br⁻, I⁻), aqueous solution | AgCl | [AgCl₂]⁻ | only concentrated chloride dissolves AgCl | easy | concept book |
| AgNO₃, thermal decomposition | Ag | Ag₂O | silver oxide falls apart too, so the metal is left | easy | concept book |
| Ag₂O, glucose, NH₃, tollens' reagent, warm | Ag | AgO | heat drives oxygen out, not in | easy | concept book |
| CrO₄²⁻, H₂O₂, H⁺, acid medium, extract into ether/amyl alcohol | CrO₅ | Cr³⁺ | in the cold ether layer the blue peroxide survives | easy | concept book |
| Cr₂O₇²⁻, H⁺, reducing agent, acid medium | Cr³⁺ | Cr²⁺ | common reducing agents stop at Cr³⁺ | easy | concept book |
| Cu(NO₃)₂, 250°C | CuO | Cu(NO₂)₂ | only alkali-metal nitrates stop at the nitrite | easy | concept book |
| Cu(OH)₂, heating | CuO | Cu₂O | gentle heating only drives out water | easy | concept book |
| Cu, H₂SO₄, O₂ | CuSO₄ | Cu₂SO₄ | air takes copper to +2 | easy | concept book |
| Cu, O₂, heating | CuO | Cu₂O | in enough air below 1100 °C the black CuO forms | easy | concept book |
| CuCl₂, Cl⁻ (conc.), excess chloride | [CuCl₄]²⁻ | [CuCl₂]⁻ | excess chloride does not reduce Cu²⁺ | easy | concept book |
| CuCl₂, Cu, conc. HCl, boiled, then poured into much water to give a white solid | CuCl | Cu₂O | water only dilutes the chloride, so CuCl separates | easy | concept book, CuCl2 with copper |
| CuO, >1100°C | Cu₂O | Cu | above 1100 °C CuO loses only half of its oxygen | easy | concept book |
| CuO, H₂SO₄, acid dissolution | CuSO₄ | Cu₂SO₄ | the acid does not reduce CuO | easy | concept book |
| Fe, H₂SO₄, dilute acid | FeSO₄ | Fe₂(SO₄)₃ | dilute acid takes iron only to +2 | easy | concept book |
| FeCl₂, O₂, heating in air | FeCl₃ | FeOCl | oxygen oxidises Fe²⁺ and the chloride is left | easy | concept book |
| FeCl₂, steam, strong heating, black magnetic solid | Fe₃O₄ | Fe₂O₃ | steam takes iron to the mixed oxide | easy | concept book, FeCl2 with steam |
| FeCl₃, H₂, heating | FeCl₂ | Fe | hydrogen takes iron only to +2 | easy | concept book |
| FeCr₂O₄, Na₂CO₃, O₂, roasting with lime (CaO), high temperature | Na₂CrO₄ | Na₂Cr₂O₇ | in the alkaline melt chromate forms, dichromate only after acid is added | easy | concept book |
| FeC₂O₄, heating in absence of air | FeO | Fe₂O₃ | without air iron stays +2 | easy | concept book |
| FeO, slow cooling | Fe₃O₄ | Fe₂O₃ | on slow cooling FeO splits into Fe and Fe₃O₄ | easy | concept book |
| FeS, H₂SO₄ | FeSO₄ | Fe₂(SO₄)₃ | the dilute acid does not oxidise Fe²⁺ | easy | concept book |
| FeSO₄, KMnO₄, H⁺, acid medium | Fe³⁺ | FeO₄²⁻ | permanganate takes iron only to +3 | easy | concept book |
| FeSO₄, O₂, H₂O, no acid added | Fe(OH)SO₄ | Fe₂(SO₄)₃ | without added acid the basic sulphate forms | easy, Luna disagrees | concept book, FeSO4 in air |
| KMnO₄, OH⁻, reducing agent, alkaline medium | MnO₂ | Mn(OH)₂ | in alkali permanganate stops at +4 | easy | concept book |
| K₂MnO₄, Cl₂, oxidation in alkaline medium | KMnO₄ | MnO₂ | chlorine oxidises all the manganate, with no disproportionation | easy | concept book |
| Na₂CrO₄, H₂SO₄, acidification, crystallisation of Na₂SO₄ at >32°C | Na₂Cr₂O₇ | Cr₂(SO₄)₃ | acid turns chromate into dichromate without reduction: Cr stays +6 | easy | concept book |
| Na₂Cr₂O₇, KCl, fractional crystallisation | K₂Cr₂O₇ | K₂CrO₄ | no alkali is there to turn dichromate into chromate | easy | concept book |
| Zn(NO₃)₂, heating | ZnO | Zn(NO₂)₂ | only alkali-metal nitrates stop at the nitrite | easy | concept book |
| Zn(OH)₂, heating | ZnO | Zn | heating only drives out water | easy | concept book |
| Zn, Cl₂, anhydrous preparation | ZnCl₂ | Zn₂Cl₂ | zinc has no stable +1 chloride | easy | concept book |
| Zn, O₂, burning | ZnO | ZnO₂ | burning gives the oxide, not the peroxide | easy | concept book |
| ZnCO₃, heating | ZnO | Zn | the metal needs carbon as well | easy | concept book |
| ZnCl₂, H₂S, aqueous | ZnS | Zn(HS)₂ | the sulphide precipitates | easy | concept book |
| ZnCl₂, heating, hydrolysis | Zn(OH)Cl | ZnCl₂ | the hydrate hydrolyses itself when heated | easy | concept book |
| ZnO, HCl, acid | ZnCl₂ | Zn(OH)Cl | excess acid gives the normal chloride | easy | concept book |
| ZnO, H₂, C, heating | Zn | ZnS | carbon takes the oxygen and zinc distils off | easy | concept book |
| ZnO, NaOH, concentrated alkali | Na₂ZnO₂ | Zn(OH)₂ | concentrated alkali dissolves ZnO as zincate | easy | concept book |
| ZnSO₄, BaS, 50-60°C | ZnS | Zn(OH)₂ | BaS brings sulphide, and both products are insoluble | easy | concept book |
| ZnSO₄, strong heating | ZnO | ZnS | heat drives out sulphur oxides and reduces no sulphate | easy | concept book |
| Al, NaOH, H₂O, room temperature/warm | Na[Al(OH)₄] | Al(OH)₃ | aluminium dissolves in alkali as the aluminate | easy | concept book |
| Al₄C₃, HCl, acid treatment | CH₄ | C₂H₂ | aluminium carbide is a methanide, not an acetylide | easy | concept book |
| BCl₃, Li[AlH₄], ether, dry | B₂H₆ | BH₃ | BH₃ is not stable alone: it forms the dimer | easy | concept book |
| BF₃, BF₃ : NaH = 1 : 3, 450 K | B₂H₆ | NaBH₄ | with no excess of NaH diborane escapes | easy | JEE Main 2022 25Jul-M Q10 |
| C, H₂O, 1000°C, red hot coke | CO | CO₂ | red-hot coke reduces steam to CO and H₂ at 1000 °C | easy | concept book |
| CH₄, H₂O, Ni catalyst, 800-900°C | CO | CO₂ | over nickel at 800 °C with no excess steam CO forms | easy | concept book |
| CO, H₂, Cu/Zn catalyst, 300°C | CH₃OH | CH₄ | copper and zinc give methanol, nickel gives methane | easy | concept book |
| CO, H₂O, iron/copper catalyst, 400°C, shift converter | CO₂ | HCOOH | with steam over the catalyst CO is oxidised | easy | concept book |
| CaH₂, H₂O, room temperature | Ca(OH)₂ | CaO | hydrolysis gives the hydroxide | easy | concept book |
| Ca₃P₂, H₂SO₄, acid treatment | PH₃ | P₂H₄ | each P³⁻ takes up three H⁺ | easy | concept book |
| Cl₂, H₂, light, room temp | HCl | HClO | hydrogen brings no oxygen | easy | concept book |
| H₂, O₂, ignition | H₂O | H₂O₂ | burning goes on to water | easy | concept book |
| H₃AsO₃, Na[BH₄], aqueous solution | AsH₃ | As | borohydride takes arsenic down to −3 | easy | concept book |
| LiH, AlCl₃, ether, room temp | Li[AlH₄] | AlH₃ | excess hydride adds to AlH₃ | easy | concept book |
| LiH, H₂O, room temperature | LiOH | Li₂O | water gives the hydroxide | easy | concept book |
| NaBH₄, H₂O | NaBO₂ | B₂H₆ | water takes borohydride to borate | easy | concept book, NaBH4 with water |
| NaH, B(OCH₃)₃, heating | Na[BH₄] | B₂H₆ | excess hydride keeps boron as borohydride | easy | concept book |
| NaH, CO₂, high temperature | HCOONa | Na₂CO₃ | hydride adds to carbon and reduces it to formate | easy | concept book |
| N₂, H₂, activated Fe catalyst, 380-450°C, 200 atm | NH₃ | N₂H₄ | the iron catalyst gives ammonia only | easy | concept book |
| SiCl₄, NaH, ether or high temp | SiH₄ | Si | the hydride replaces chlorine and does not reduce to the element | easy | concept book |
| TiCl₄, Mg, inert atmosphere (Ar) | Ti | TiCl₃ | excess magnesium takes titanium down to the metal | easy | concept book |
| Zn, dil. H₂SO₄, room temperature | ZnSO₄ | ZnS | dilute acid is reduced to H₂, not at its sulphur | easy | concept book |
| Al₂(CH₃)₆, H₂O, room temperature, hydrolysis | Al(OH)₃ | Al₂O₃ | water takes all methyl groups off as CH₄ and leaves the hydroxide | easy | concept book |
| Al₄C₃, H₂O, hydrolysis | Al(OH)₃ | Al₂O₃ | hydrolysis gives the hydroxide | easy | concept book |
| BCl₃, H₂O, room temperature | H₃BO₃ | B₂O₃ | in water the acid forms, not the oxide | easy | concept book |
| Be₂C, H₂O, hydrolysis | Be(OH)₂ | BeO | hydrolysis gives the hydroxide | easy | concept book |
| BiCl₃, H₂O, room temperature | BiOCl | Bi(OH)₃ | the hydrolysis stops at the oxychloride | easy | concept book |
| CCl₄, steam, CCl₄ : H₂O = 1 : 1, 500 °C | COCl₂ | CO₂ | one mole of water replaces two of the four chlorines | easy | concept book, CCl4 with steam |
| CO₂, H₂O | H₂CO₃ | HCOOH | water adds without reduction | easy | concept book |
| Ca, H₂O | Ca(OH)₂ | CaO | with water the hydroxide forms | easy | concept book |
| CaCN₂, H₂O, hydrolysis | CaCO₃ | Ca(CN)₂ | water takes the nitrogen out as NH₃ | easy | concept book |
| CaC₂, H₂O, hydrolysis | Ca(OH)₂ | CaO | hydrolysis gives the hydroxide | easy | concept book |
| CaO, H₂O | Ca(OH)₂ | CaO₂ | water oxidises nothing here | easy | concept book |
| Ca₃P₂, H₂O, hydrolysis | Ca(OH)₂ | CaO | hydrolysis gives the hydroxide | easy | concept book |
| H₂O, SiH₄, OH⁻ (catalyst), trace alkali | H₂ | O₂ | the hydride reduces the water | easy | concept book |
| H₂SO₅, H₂O | H₂SO₄ | H₂SO₃ | sulphur stays +6, the peroxide oxygen leaves as H₂O₂ | easy | concept book |
| Mg₂C₃, H₂O, hydrolysis | Mg(OH)₂ | MgO | hydrolysis gives the hydroxide | easy | concept book |
| Mg₃N₂, H₂O, hydrolysis | Mg(OH)₂ | MgO | hydrolysis gives the hydroxide | easy | concept book |
| Na₂SO₃, H₂O, salt hydrolysis | NaHSO₃ | H₂SO₃ | hydrolysis of the sulphite ion stops after one proton | easy | concept book |
| N₂O₃, H₂O, room temperature | HNO₂ | HNO₃ | N₂O₃ is the anhydride of nitrous acid | easy | concept book |
| N₂O₅, H₂O, room temperature | HNO₃ | HNO₂ | N₂O₅ is the anhydride of nitric acid | easy | concept book |
| POCl₃, H₂O | H₃PO₄ | HPO₃ | all three chlorines are replaced by OH | easy | concept book |
| P₄S₁₀, H₂O, hydrolysis | H₃PO₄ | H₃PO₃ | phosphorus is already +5 in P₄S₁₀ | easy | concept book |
| SF₄, H₂O, the sulphur leaves as a gas | SO₂ | SO₃ | hydrolysis keeps sulphur at +4 | easy | concept book, SF4 with water |
| SO₃, H₂O | H₂SO₄ | H₂S₂O₇ | with enough water sulphuric acid forms | easy | concept book |
| SiCl₄, H₂O, room temperature | Si(OH)₄ | SiOCl₂ | water replaces all four chlorines | easy | concept book |
| SiF₄, H₂O, room temperature | H₂[SiF₆] | Si(OH)₄ | the HF adds to more SiF₄ | easy | concept book |
| TeF₆, H₂O, room temperature | Te(OH)₆ | H₂TeO₄ | tellurium is large enough for six OH groups, unlike sulphur | easy | concept book |
| Ag₂S, NaCN, O₂, cyanide process, air bubbling | [Ag(CN)₂]⁻ | AgCN | excess cyanide dissolves AgCN as the complex | easy | concept book |
| Al₂O₃, NaOH | [Al(OH)₄]⁻ | Al(OH)₃ | alkali dissolves the amphoteric oxide | easy | concept book |
| Al₂O₃, cryolite, fluorspar | Al | Al₄C₃ | the carbon anode only takes up the oxygen | easy | concept book |
| Au, NaCN, O₂, cyanide process, air | [Au(CN)₂]⁻ | [Au(CN)₄]⁻ | air with cyanide takes gold only to +1 | easy | concept book |
| CaCO₃, Fe-Si (ferrosilicon), heating at 1200°C in a closed container | Mg | MgO | ferrosilicon takes the oxygen and magnesium distils off | easy | concept book |
| CaCO₃, SiO₂, In blast furnace | CaSiO₃ | Ca₂SiO₄ | in the blast furnace the slag is the metasilicate | easy | concept book |
| CaCO₃, heating (calcination) in limited air | CaO | Ca | heat drives out only CO₂ | easy | concept book |
| Cr₂O₃, Al powder, ignition | Cr | CrO | aluminium takes out all the oxygen | easy | concept book |
| CuSO₄, ZnS, froth flotation, activator | CuS | Cu₂S | hydrogen sulphide only precipitates Cu²⁺ | easy | concept book |
| Cu₂S, O₂, roasting in enough air, no later heating with Cu₂S | Cu₂O | CuO | on roasting copper stays +1 | easy | concept book, Cu2S roasting |
| FeS₂, O₂, roasting in excess air | Fe₂O₃ | FeO | excess air takes iron to +3 | easy | concept book |
| MgCl₂, NaCl (flux) | Mg | Mg(OH)₂ | the melt holds no water | easy | concept book |
| MgO, carbon reduction at ~2000°C, shock cooling | Mg | MgC₂ | at 2000 °C with shock cooling the metal is caught | easy | concept book |
| NaCl, CaCl₂ (flux), electrolysis of molten NaCl with CaCl₂ | Na | NaOH | the melt holds no water | easy | concept book |
| Ni(CO)₄, 150–180°C | Ni | NiO | the carbonyl falls apart into metal and CO | easy | concept book |
| Ni, CO, 50–60°C | Ni(CO)₄ | Ni(CO)₆ | nickel with ten d electrons needs four CO for 18 electrons | easy | concept book |
| PbS, O₂, partial roasting for self-reduction | PbO | PbO₂ | roasting leaves lead at +2 | easy | concept book |
| PbSO₄, C, smelting | PbS | Pb | carbon reduces the sulphate to the sulphide first | easy | concept book |
| SnO₂, C (coke), smelting at high temperature | Sn | SnO | coke takes out all the oxygen | easy | concept book |
| ZnS, O₂, roasting at >850°C with controlled air | ZnO | ZnSO₄ | above 850 °C the sulphate does not last | easy | concept book |
| Zr, I₂ vapour, then decomposition at ~1400°C on hot filament | ZrI₄ | ZrI₂ | the volatile iodide is that of Zr(IV) | easy | concept book |
| [Ag(CN)₂]⁻, Zn dust, cyanide process | [Zn(CN)₄]²⁻ | [Zn(CN)₂] | Zn²⁺ binds four cyanides | easy | concept book |
| Al(OH)₃, NaOH, excess alkali | Na[Al(OH)₄] | Al₂O₃ | excess alkali dissolves the amphoteric hydroxide | easy | concept book |
| Al, Fe₂O₃, ignition | Al₂O₃ | FeAl₂O₄ | all the iron leaves as the metal | easy | concept book |
| Al, H₂O, amalgamated Al | Al(OH)₃ | Al₂O₃ | in water the hydroxide forms, without heating no oxide | easy | concept book |
| Al, N₂, high temperature | AlN | AlN₃ | nitrogen gas gives the nitride | easy | concept book |
| AlCl₃, acidified water | [Al(H₂O)₆]³⁺ | [Al(OH)₄]⁻ | in acid aluminium keeps six water molecules | easy, Luna disagrees | JEE Main 2024 30Jan-M Q48 |
| Al₂O₃, C, Cl₂, heat | AlCl₃ | Al₄C₃ | with chlorine present the carbon only takes the oxygen | easy | concept book |
| Al₂O₃, NaOH, aqueous, Bayer's process | Na[Al(OH)₄] | Al(OH)₃ | alkali dissolves the amphoteric oxide | easy | concept book |
| AsH₃, heating | As | As₂H₄ | heat takes away all the hydrogen, as in Marsh's test | easy | concept book |
| B, NaOH, fused alkali | Na₃BO₃ | Na₂B₄O₇ | excess fused alkali gives the orthoborate | easy | concept book |
| B, N₂, very high temperature | BN | B₃N₄ | boron has three valences against three of nitrogen | easy | concept book |
| B, O₂, high temperature | B₂O₃ | BO₂ | boron reaches +3, not +4 as carbon does | easy | concept book |
| BCl₃, Hg, low pressure | B₂Cl₄ | B | mercury takes only one chlorine from each boron | easy | concept book |
| BCl₃, NH₄Cl, 140 °C, a ring compound | B₃N₃H₃Cl₃ | B₃N₃H₆ | borazine needs a hydride as well | easy | concept book, BCl3 with NH4Cl |
| Br₂, I⁻, aqueous | Br⁻ | BrO₃⁻ | iodide reduces bromine | easy | concept book |
| Br₂, excess F₂ | BrF₅ | BrF₃ | excess fluorine goes to the pentafluoride | easy | JEE Main 2022 25Jul-M Q11 |
| B₂H₆, H₂O, hydrolysis | H₃BO₃ | B₂O₃ | in water the acid forms | easy | concept book |
| B₂H₆, O₂, ignition | B₂O₃ | H₃BO₃ | at the temperature of burning the oxide is left | easy | concept book |
| B₂O₃, CaF₂, H₂SO₄, heating | BF₃ | HBF₄ | conc. H₂SO₄ takes the water away, so the gas BF₃ escapes | easy | concept book |
| B₂O₃, H₂, Al, 750 atm, 150°C | B₂H₆ | B | hydrogen under pressure takes boron to the hydride | easy | concept book |
| B₂O₃, Na/K/Mg/Al, high temperature reduction | B | Mg₃B₂ | with no excess of the metal the element is left | easy | concept book |
| B₃N₃H₃Cl₃, NaBH₄, reduction | B₃N₃H₆ | B₂H₆ | the hydride replaces chlorine and keeps the ring | easy | concept book |
| B₃N₃H₆, HCl, room temperature | B₃N₃H₉Cl₃ | B₃N₃H₅Cl | borazine adds HCl across its polar B–N bonds, unlike benzene | easy | concept book |
| C, S, 850°C | CS₂ | CS | carbon takes up two sulphur atoms, as in CO₂ | easy | concept book |
| CH₄, S, 600°C, Al₂O₃ catalyst | CS₂ | CH₃SH | at 600 °C sulphur takes away all the hydrogen | easy | concept book |
| CO, Cl₂, sunlight/catalyst | COCl₂ | CCl₄ | chlorine only adds to CO | easy | concept book |
| COCl₂, NH₃, gas phase | NH₂CONH₂ | NH₄OCN | the amide forms, not its isomer | easy | concept book |
| CaCO₃, HCl, room temperature | CaCl₂ | Ca(OCl)₂ | chloride from HCl stays −1 | easy | concept book |
| CaF₂, H₂SO₄, heating | HF | F₂ | sulphuric acid cannot oxidise fluoride | easy | concept book |
| CaO, 2200°C | CaC₂ | Ca | carbon gives the carbide, not the metal | easy | concept book |
| Cl₂, Br⁻, aqueous | Cl⁻ | ClO⁻ | chlorine is the oxidant and is reduced | easy | concept book |
| HNO₃, Cu, conc. HNO₃, concentrated acid | Cu(NO₃)₂ | Cu(NO₂)₂ | the nitrate ion stays with copper, NO₂ leaves as a gas | easy | concept book |
| H₂S, SO₂, catalyst | S | SO₃ | H₂S and SO₂ meet at sulphur | easy | concept book |
| H₂S, burning in excess O₂ | SO₂ | SO₃ | burning gives SO₂, and SO₃ needs a catalyst | easy | concept book, H2S burning |
| H₂S₂O₇, H₂O, dilution | H₂SO₄ | H₂SO₃ | sulphur stays +6 on dilution | easy | concept book |
| H₂S₂O₈, H₂O, hydrolysis | H₂SO₄ | H₂S₂O₇ | water breaks the peroxide bridge | easy | concept book |
| H₃BO₃, CH₃OH, conc. H₂SO₄, warm, ignite | B(OCH₃)₃ | B₂O₃ | with methanol the volatile ester forms | easy | concept book |
| H₃BO₃, HF, aqueous solution | HBF₄ | BF₃ | in aqueous HF boron takes up a fourth fluoride | easy | concept book |
| I₂, S₂O₃²⁻, aqueous | I⁻ | IO₃⁻ | thiosulphate reduces iodine | easy | concept book |
| I₂, conc. HNO₃, hot | HIO₃ | HIO₄ | nitric acid takes iodine only to +5 | easy | JEE Main 2022 28Jul-E Q7 |
| KI, H₂O₂, H⁺, acid | I₂ | KIO₃ | hydrogen peroxide stops at iodine | easy | concept book |
| KNO₃, KNO₃ : S : C = 2 : 1 : 3, ignition | K₂S | K₂SO₄ | the carbon takes all the oxygen | easy | concept book, gunpowder |
| Li[AlH₄], AlCl₃, ether, controlled | LiCl | Li[AlCl₄] | the hydride goes to aluminium and lithium leaves as LiCl | easy | concept book |
| NH₃, H₂O, aqueous | NH₄OH | NH₄⁺ | the question asks for the neutral formula | easy | concept book |
| NH₄Cl, NaOH, warm | NH₃ | N₂ | alkali takes a proton and oxidises nothing | easy | concept book |
| NH₄NO₂, 60-70°C | N₂ | N₂O | ammonium nitrite gives N₂, it is the nitrate that gives N₂O | easy | concept book |
| NO, NO₂, low temperature | N₂O₃ | N₂O₄ | NO and NO₂ join in the cold | easy | concept book |
| NO, O₂, room temperature | NO₂ | N₂O₃ | excess oxygen takes NO to NO₂ at room temperature | easy | concept book |
| NO₂, cooling | N₂O₄ | N₂O₃ | NO₂ only pairs on cooling | easy | concept book |
| NO₂⁻, NH₄⁺, boiling | N₂ | N₂O | NH₄⁺ with NO₂⁻ gives N₂, it is the nitrate that gives N₂O | easy | concept book |
| NaBr, MnO₂, H₂SO₄, heating | Br₂ | HBr | with MnO₂ the bromide is oxidised | easy | concept book |
| NaCl, H₂SO₄, 150°C then 550°C | HCl | Cl₂ | conc. H₂SO₄ oxidises bromide and iodide but not chloride | easy | concept book |
| NaClO₃, MnO₂ catalyst, heating | NaCl | NaClO₄ | with the catalyst chlorate goes straight to chloride and O₂ | easy | concept book |
| NaI, MnO₂, H₂SO₄, heating | I₂ | HI | the iodide is oxidised | easy | concept book |
| Na[BH₄], I₂, diglyme solution | B₂H₆ | BH₃ | BH₃ is not stable alone: it forms the dimer | easy | concept book |
| Na₂B₄O₇, HCl, H₂O, acidification | H₃BO₃ | B₂O₃ | from water boric acid crystallises | easy | concept book |
| Na₂B₄O₇, HF, H₂SO₄, heating | BF₃ | HBF₄ | conc. H₂SO₄ takes the water away, so the gas BF₃ escapes | easy | concept book |
| Na₂CO₃, SiO₂, 1400°C | Na₂SiO₃ | Na₄SiO₄ | one mole of each gives the metasilicate | easy | concept book |
| Na₂SO₃, S, boiling | Na₂S₂O₃ | Na₂S₂O₄ | sulphur adds to the sulphite ion | easy | concept book |
| PCl₃, Cl₂, chlorination | PCl₅ | P₂Cl₄ | chlorine adds to PCl₃ | easy | concept book |
| PCl₅, H₂O, complete hydrolysis | H₃PO₄ | POCl₃ | excess water takes the hydrolysis to the end | easy | concept book |
| PCl₅, H₂O, controlled hydrolysis | POCl₃ | H₃PO₄ | with little water the hydrolysis stops at POCl₃ | easy | concept book |
| PH₃, HBr, anhydrous | PH₄Br | PBr₃ | HBr only gives its proton to PH₃ | easy | concept book |
| PbO, NaOH, H₂O, aqueous | Na₂[Pb(OH)₄] | Pb(OH)₂ | excess alkali dissolves the amphoteric oxide | easy | concept book |
| PbO₂, NaOH, H₂O, aqueous | Na₂[Pb(OH)₆] | Na₂[Pb(OH)₄] | lead stays +4 | easy | concept book |
| PbO₂, SO₂, room temperature | PbSO₄ | PbSO₃ | PbO₂ oxidises SO₂ to sulphate | easy | concept book |
| PbO₂, concentrated HCl | PbCl₂ | PbCl₄ | PbO₂ oxidises chloride and lead ends as +2 | easy | concept book |
| Pb₃O₄, HNO₃, dilute acid | Pb(NO₃)₂ | Pb(NO₃)₄ | a third of the lead stays behind as PbO₂ | easy | concept book |
| PdCl₂, CO, aqueous | Pd | Pd(CO)₄ | CO reduces palladium chloride to the black metal | easy | concept book |
| P₄O₁₀, H₂O, hydrolysis | H₃PO₄ | HPO₃ | with enough water the hydrolysis goes to the ortho acid | easy | concept book |
| P₄O₆, H₂O, hydrolysis | H₃PO₃ | H₃PO₄ | phosphorus stays +3 | easy | concept book |
| S, O₂, burning | SO₂ | SO₃ | burning gives SO₂, and SO₃ needs a catalyst | easy | concept book |
| SO₂, H₂S, room temperature | S | SO₃ | SO₂ is the oxidant towards H₂S | easy | concept book |
| SO₂, K₂Cr₂O₇, H₂SO₄, acid medium | Cr₂(SO₄)₃ | Cr₂(SO₃)₃ | dichromate oxidises SO₂ to sulphate | easy | concept book |
| SO₂, O₂, V₂O₅ catalyst, 400-500°C | SO₃ | S₂O₃ | oxygen over V₂O₅ takes sulphur to +6 | easy | concept book |
| SO₃, H₂SO₄, absorption | H₂S₂O₇ | H₂S₂O₈ | SO₃ only adds to the acid and makes no peroxide | easy | concept book |
| SiO₂, 2000-2500°C | SiC | Si | excess carbon goes on to the carbide | easy | concept book |
| SiO₂, NaOH, fused or concentrated | Na₂SiO₃ | Na₄SiO₄ | two moles of alkali give the metasilicate | easy | concept book |
| SnCl₂, HgCl₂, aqueous | SnCl₄ | Sn | Sn²⁺ is the reducing agent here and is oxidised | easy | concept book |
| SnC₂O₄, heating in absence of air | SnO | SnO₂ | without air tin stays +2 | easy | concept book |
| SnO, NaOH, H₂O, cold | Na₂[Sn(OH)₄] | Na₂[Sn(OH)₆] | in the cold tin stays +2 | easy | concept book |
| XeF₂, H₂O, slow hydrolysis | Xe | XeO₃ | XeF₂ oxidises water and ends as Xe | easy | concept book |
| Ag⁺, dil. HCl, room temperature | AgCl | [AgCl₂]⁻ | only concentrated chloride dissolves AgCl | easy | concept book |
| Al³⁺, NH₄OH, ammonical medium with NH₄Cl | Al(OH)₃ | [Al(OH)₄]⁻ | ammonia with NH₄Cl is too weak a base to dissolve Al(OH)₃ | easy | concept book |
| Br⁻, Cl₂ water, CCl₄, CHCl₃, CS₂, room temperature | Br₂ | BrO₃⁻ | a little chlorine water stops at bromine | easy | concept book |
| Ca²⁺, (NH₄)₂CO₃, ammonical with NH₄Cl | CaCO₃ | Ca(HCO₃)₂ | the ammoniacal solution keeps the carbonate ion | easy | concept book |
| Cl⁻, conc. H₂SO₄, warm | HCl | Cl₂ | conc. H₂SO₄ oxidises bromide and iodide but not chloride | easy | concept book |
| C₂O₄²⁻, conc. H₂SO₄, MnO₂, warm | CO₂ | CO | MnO₂ oxidises the CO as well | easy | concept book |
| NH₄⁺, NaOH, warm | NH₃ | N₂ | alkali takes a proton and oxidises nothing | easy | concept book |
| SO₃²⁻, Zn, dil. H₂SO₄, the gas turns lead acetate paper black | H₂S | SO₂ | zinc and acid reduce the SO₂ further | easy, Luna disagrees | concept book, sulphite with zinc and acid |
| S²⁻, dil. HCl, dil. H₂SO₄, warm | H₂S | SO₂ | sulphide gives H₂S, it is sulphite that gives SO₂ | easy | concept book |
| (NH₄)₂BeF₄, heating | BeF₂ | BeO | ammonia and HF leave, and no oxygen is there | easy | JEE Main 2023 24Jan-M Q32 |
| BaO, O₂, 500°C, high pressure | BaO₂ | Ba(O₂)₂ | barium gives the peroxide, the superoxide is for K, Rb and Cs | easy | concept book |
| BaO₂, HCl | BaCl₂ | Ba(OCl)₂ | the acid sets H₂O₂ free and chloride stays −1 | easy | concept book |
| Be(OH)₂, CH₃COOH, evaporation | [Be₄O(CH₃COO)₆] | Be(CH₃COO)₂ | beryllium gives the basic acetate around one oxygen atom | easy | concept book |
| Be, NaOH, H₂O, hot concentrated alkali, H₂ is given off | Na₂[Be(OH)₄] | Be(OH)₂ | beryllium is amphoteric | easy | concept book, Be with NaOH |
| BeCl₂, Cl⁻, excess chloride | [BeCl₄]²⁻ | [BeCl₆]⁴⁻ | beryllium has no d orbitals and takes four ligands | easy | concept book |
| BeO, Cl₂, 700°C | BeCl₂ | Be(OCl)₂ | chlorine replaces the oxygen | easy | concept book |
| BeO, NH₃, HF, heating | (NH₄)₂[BeF₄] | BeF₂ | excess ammonium fluoride gives the complex | easy | concept book |
| Ca(HCO₃)₂, boiling | CaCO₃ | CaO | boiling water is far too cold to decompose the carbonate | easy | concept book |
| Ca(OH)₂, passing Cl₂ into slaked lime | Ca(OCl)₂ | Ca(ClO₃)₂ | in the cold chlorine gives hypochlorite, not chlorate | easy | concept book |
| CaCN₂, H₂SO₄, acid treatment | H₂NCN | HCN | acid sets cyanamide free, not hydrogen cyanide | easy | concept book |
| CaCO₃, CO₂, H₂O | Ca(HCO₃)₂ | Ca(OH)₂ | CO₂ and water dissolve it as the hydrogencarbonate | easy | concept book |
| CaC₂, N₂, electric furnace, 1100°C | CaCN₂ | Ca(CN)₂ | calcium carbide gives the cyanamide with N₂, not the cyanide | easy | concept book |
| CaSO₄, Na₂CO₃ | CaCO₃ | Ca(HCO₃)₂ | the carbonate ion precipitates calcium at once | easy | concept book |
| Ca₃N₂, H₂O, hydrolysis | Ca(OH)₂ | CaO | hydrolysis gives the hydroxide | easy | concept book |
| H₂NCN, H₂O, pH<2 or >12 | NH₂CONH₂ | NH₄OCN | water adds and gives the amide | easy | concept book |
| K, burning in excess O₂ | KO₂ | K₂O | potassium burns to the superoxide | easy | concept book |
| K, graphite, heating in vacuum | C₈K | K₂C₂ | potassium goes between the layers of graphite | easy | concept book |
| KI, I₂, room temperature | KI₃ | KIO₃ | iodine only adds to iodide | easy | concept book |
| KO₂, CO₂, room temperature | K₂CO₃ | K₂O | the superoxide takes up CO₂ and gives O₂ off | easy | concept book |
| KO₂, H₂O, room temperature | KOH | K₂O | water gives the hydroxide, H₂O₂ and O₂ | easy | concept book |
| Li, C, high temperature | Li₂C₂ | Li₄C | lithium gives the acetylide | easy | concept book |
| Li, N₂, high temperature | Li₃N | LiN₃ | lithium gives the nitride, not the azide | easy | concept book |
| LiNO₃, strong heating | Li₂O | LiNO₂ | lithium nitrate behaves like magnesium nitrate | easy | JEE Main 2023 30Jan-E Q31 |
| Mg(OH)₂, HCl | MgCl₂ | Mg(OH)Cl | excess acid dissolves the base completely | easy | concept book |
| Mg, H₂O (hot), hot water | Mg(OH)₂ | MgO | hot water gives the hydroxide, steam the oxide | easy | concept book |
| NaH, B(OCH₃)₃, heating | NaBH₄ | B₂H₆ | excess hydride keeps boron as borohydride | easy | concept book |
| NaHCO₃, 50-100°C | Na₂CO₃ | Na₂O | sodium carbonate does not decompose | easy | concept book |
| NaNO₂, NH₄Cl, boiling | N₂ | N₂O | NH₄⁺ with NO₂⁻ gives N₂, it is the nitrate that gives N₂O | easy | concept book |
| NaOH, Al₂O₃, aqueous | NaAlO₂ | Na₃AlO₃ | the book writes the meta-aluminate | easy | concept book |
| NaOH, HCl | NaCl | NaOCl | chloride from HCl stays −1 | easy | concept book |
| Na₂CO₃, Ca(OH)₂, aqueous | CaCO₃ | Ca(HCO₃)₂ | lime water has no CO₂ to spare | easy | concept book |
| Na₂C₂, H₂O, hydrolysis | NaOH | Na₂O | water gives the hydroxide | easy | concept book |
| Na₂O, excess O₂ | Na₂O₂ | NaO₂ | sodium stops at the peroxide | easy | concept book |
| Na₂O₂, CO₂, room temperature | Na₂CO₃ | NaHCO₃ | dry CO₂ gives the carbonate | easy | concept book |
| Na₂O₂, H₂O, room temperature | NaOH | Na₂O | water gives the hydroxide | easy | concept book |
| Na₂S, O₂, H₂O, oxidation | Na₂S₂O₃ | Na₂SO₄ | moist air takes the sulphide to thiosulphate | easy | concept book |
| Na₂SO₄, C, high temperature | Na₂S | Na₂SO₃ | carbon at high temperature takes out all the oxygen | easy | concept book |
| CoCl₃, NH₃ | [Co(NH₃)₆]Cl₃ | [Co(NH₃)₆]Cl₂ | ammonia does not reduce Co³⁺ | not used yet | concept book |
| Fe(CN)₂, KCN, aqueous solution | K₄[Fe(CN)₆] | K₃[Fe(CN)₆] | without an oxidant iron stays +2 | not used yet | concept book |
| K₃[Fe(CN)₆], KI, strongly acidic solution | K₄[Fe(CN)₆] | Fe₄[Fe(CN)₆]₃ | iodide reduces the iron inside the complex | not used yet | JEE Advanced 2024P2_Q16, 2024P2_Q17 |
| ZnSO₄, Na₂CO₃, precipitation, calcination | ZnCO₃ | ZnCO₃ | the alkaline carbonate solution precipitates the basic carbonate | not used yet | concept book |
| GeH₄, silent electric discharge | Ge₂H₆ | Ge | the silent discharge joins two molecules | not used yet | concept book |
| H₂, high temperature, electric arc, UV | H | H⁺ | the arc splits the molecule into atoms, not ions | not used yet | concept book |
| SbCl₃, H₂O, room temperature | SbOCl | Sb(OH)₃ | the hydrolysis stops at the oxychloride | not used yet | concept book |
| ZrI₄, hot tungsten filament, ~1400°C | Zr | ZrI₂ | on the hot filament the iodide falls apart into the elements | not used yet | concept book |
| (CH₃)₃SiCl, H₂O, hydrolysis | (CH₃)₃SiOH | (CH₃)₂Si(OH)₂ | water takes chlorine, not a methyl group | not used yet | concept book |
| [HXeO₄]⁻, OH⁻, alkaline | [XeO₆]⁴⁻ | [XeO₄]²⁻ | HXeO₄⁻ disproportionates to perxenate and Xe | not used yet | concept book |
| Cu²⁺, K₄[Fe(CN)₆], room temperature | Cu₂[Fe(CN)₆] | Cu₃[Fe(CN)₆]₂ | the reagent is the iron(II) complex with charge −4 | not used yet | concept book |
| Fe²⁺, K₃[Fe(CN)₆], room temperature | Fe₃[Fe(CN)₆]₂ | Fe₂[Fe(CN)₆] | the reagent is the iron(III) complex with charge −3 | not used yet | concept book |
| Fe³⁺, K₄[Fe(CN)₆], room temperature | Fe₄[Fe(CN)₆]₃ | Fe₃[Fe(CN)₆]₂ | iron(III) meets the iron(II) complex with charge −4 | not used yet | concept book |
| K⁺, Na₃Co(NO₂)₆, acetic acid medium | K₂Na[Co(NO₂)₆] | K₃[Co(NO₂)₆] | one sodium ion stays in the yellow precipitate | not used yet | concept book |
| NH₄⁺, Nessler's reagent, room temperature | HgO | HgI₂ | Nessler's reagent gives the iodide of Millon's base | not used yet | concept book |
| Ni²⁺, NH₄OH, H₂S, ammonical medium | NiS | Ni(OH)₂ | ammonia keeps nickel in solution until the sulphide comes | not used yet | concept book |
| SO₄²⁻, Hg(NO₃)₂, room temperature | HgSO₄ | HgSO₄ | hydrolysis gives the yellow basic salt | not used yet | concept book |
| Ca, H₂, high temperature | CaH₂ | CaH | calcium gives two electrons | not used yet | concept book |

## Left out, with the reason

| Trap | Reason |
|---|---|
| Mg₃B₂ with H₃PO₄: B₂H₆ for B₄H₁₀ | the acid gives a mixture; naming the four boron atoms would give the trap away |
| XeF₄ with water: XeO₃ for Xe | both form |
| (CH₃)₂SiCl₂, cement, CoZnO₂, zinc uranyl acetate | no single formula that code can compare |
| H₂ with F₂; H₂O₂ with O₃ | no other product that anyone would write |
