"""
DuijstMedia Lead Scraper
========================
Scrapet lokale bedrijven, filtert bekende contacten eruit,
beoordeelt websites en genereert kant-en-klare leads.

Gebruik:
    python scraper.py --stad "Amersfoort" --branche "kapsalon" --aantal 20

Vereisten:
    pip install requests beautifulsoup4 playwright
    playwright install chromium
"""

import argparse
import json
import re
import time
import csv
import os
from datetime import datetime
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

# ─────────────────────────────────────────────
# BLACKLIST — alle domeinen die je al benaderd hebt
# Wordt automatisch geladen vanuit known_leads.txt
# ─────────────────────────────────────────────

KNOWN_LEADS_FILE = "known_leads.txt"

# Volledige blacklist op basis van jouw historische lijsten
BUILTIN_BLACKLIST = """
klaassenbedrijfskleding.nl
bisharp.nl
dipa-engineering.nl
deknopenshop.nl
dutchdealz.nl
autoimport-service.nl
friteza.nl
dorpsslagerijtim.nl
avoffice.nl
wrscooters.nl
123kleintje.nl
ebike20.nl
artasa.nl
kosterzonwering.nl
lifemoments.nl
glashandelkoelewijn.nl
blits.bike
margomode.nl
diespens.nl
waardenburg-autos.nl
zosnel.nl
mobisolar.nl
defitnessgeneratie.nl
kost-online.com
autobedrijfvandegrootevheen.nl
toesetwegenbouw.nl
solarmaatzonnepanelen.nl
lovati.nl
3dstyleparts.com
vthmotoren.nl
blomhoogland.nl
draagjestad.nl
terveerstucadoors.nl
blomelektro.nl
massagehoogland.nl
spanjertuinen.nl
bobbelhome.com
motorzadels.nl
stofvoordesign.nl
topxenon.nl
holidaydogs.nl
ijken-bouw.nl
kleinservice.nl
mdlight.nl
bikecentrumgroenestein.nl
denoot.nl
happygardenhoogland.nl
mygpstracker.nl
branderijjoost.nl
newlifecomputers.nl
floorautos.nl
rvsafstandhouders.nl
mehmetunalautos.nl
blackcoffeeandsupplies.shop
erixs.nl
nutramin.nl
plantina.nl
buitenhuisracing.com
eikentafels.eu
eemlandvloeren.nl
automatamersfoort.nl
autovoorjou.nl
j-huurdeman.nl
printxpress.nl
hendriksmaatwerkmeubilair.nl
motex.eu
paulaldenkamp.nl
bestekshop.nl
retroloes.nl
asasystems.nl
ridderlastechniek.nl
uprepair.nl
levenspaleis.nl
skwamersfoort.nl
zen.nl
toonkamerwebshop.nl
autoveer.nl
firmazoethout.nl
speyers.com
reflex-zonetherapie.nl
systema-nederland.nl
aankoopmakelaaramersfoort.nl
thijsnatuurtuin.nl
blotevoeteninhetgras.nl
electroworlddrieenhuizen.nl
casaditalia.nl
uwfotozaak.nl
juweliernipshagen.nl
willemseschoenen.nl
waterbeddencentrumamersfoort.nl
labrie.nl
maisonpierre.nl
thebreak-amersfoort.nl
executiveconsult.nl
re5cafe.nl
slaenmeer.nl
piercingamersfoort.nl
anello.nl
famnails.nl
tokotjin.nl
robertharms.nl
wernersoptiek.nl
hairbeautiful.nl
hollandparket.nl
step-kopen.eu
kgdak.nl
deleudaktechniek.nl
autohuisamersfoort.nl
popuppallets.nl
de-afdelingcommunicatie.nl
compassium.nl
morelisse.nl
bglgoldandsilver.nl
groeneloods.nl
sportmassage67.nl
deleertafel.nl
smakenvanbuiten.nl
prijsbox.nl
voltino.nl
wegmanshop.nl
dalaznutrition.com
autobedrijfneervoort.nl
ledgo.tv
ideavending.nl
nextdayshop.nl
mmparfums.com
tenten-support.nl
jouwparket.com
skincure.nl
trimsalondekat.nl
avd-glas.com
guppyking.nl
rufusdevries.nl
smtrenovatie.nl
kwalitek.nl
hollandseslijpservice.nl
mitzy.nl
chanjee-massage.com
zonate.nl
schoonheidssalon-beautyattic.nl
fredoosterhuis.nl
bettyscorner.nl
fantasiaspa.nl
proglass.nl
52sundays.nl
joskerkhof.nl
benauticretail.nl
vanderlinden-antiquairs.nl
van-hoeijen.nl
gwriding.com
oranjewielen.nl
kijkopkleur.com
kd-massage.nl
kunstnagels.com
sylviahoutzager.nl
tamarawollenberg.nl
kapsalonpaul.nl
gloeiendegerrit.nl
gesto.nl
gremassage.nl
mindful-massagetherapie.nl
zeilmakerijpoort.nl
123firewalls.nl
gvnautomotive.nl
kiewitt.nl
a1-carcleaning.nl
campersnijders.nl
meestermotorsport.nl
antiekbunschoten.nl
huijgenmotoren.nl
bjtuinidee.nl
turboshop.nl
dekastanjeboom.nl
wolf-cars.nl
geweien.com
vitalevoeten4u.nl
luckylambo.nl
masu.today
rijschoolrapido.nl
minkautos.nl
professionalaudio.nl
scarbopianotransport.nl
relaxm.nl
zeddapiraswinkel.nl
byclemence.nl
beautyathomeeemnes.nl
beukeboom-partijenhandel.nl
evenaarnostalgie.nl
wielersportliersen.nl
123egaliseren.nl
verzamelcollecties.nl
noellesentourage.com
gooischevloerenhuys.nl
quiltstudiohetgooi.com
makkerglashandel.nl
procoatings.nl
procardio.nl
vanmondfrans.nl
landelijkevloeren.nl
adsvloerenoutlet.nl
eemlandshop.nl
gebrderooij.nl
aanhangerhureneemnes.nl
oudebouwmaterialen.nl
kenkokai.nl
carservicealex.nl
lampenkappenstudio.nl
mypeewee.nl
tachyon-motorsport.nl
tsagency.com
bugsforpets.nl
kerstbomenmakker.nl
soularium.nl
voetreflexharmonique.nl
huisontruiming-zwartblok.nl
tabeaute.nl
babettesbaksels.nl
ruttenbergontruimingen.nl
pcsg.nl
beautyandshine.nl
gonnievanoord.nl
yogacentrum-eemland.nl
gooischehond.nl
gooischwagenhuys.nl
zonnepanelenselect.nl
brouwkamer.nl
welmansautomobielen.nl
autoschadedoesburg.nl
schoonmaakbedrijf-alexandra.nl
easy-tek-dek.com
hoveniersbedrijfeversbaarn.nl
rollytoys.nl
autorijschoolsarian.nl
cynthiabeijdorff.nl
pedicurebaarn.nl
noorsetrui.nl
vandrutenwitgoed.nl
restantenopkoper.nl
stress-ademcoaching.nl
voedzameadviezen.nl
edelsmidbaarn.nl
huidenvachten.eu
braziliancuriosa.nl
dgconsultancy.com
flowinghands.nl
indebakkerij.nl
lieverduurzaam.nl
qimatters.nl
statusfamiliezaken.nl
lamplord.nl
marnixcleveringa.nl
hairbyles.nl
shrimpmania-soest.nl
phoenix.nl
cigosoest.nl
lou-vre.nl
pimsolifant.nl
twee21.nl
lexverkley.nl
onssjoppie.nl
lotscare.com
wereldwinkelsoest.nl
swarteos.nl
timajamassage.nl
in-libra.nl
coresportmassage.nl
5kronen.nl
scholtenbloemen.nl
bodhivitaal.nl
inexautos.nl
veerkrachtvoorjekind.nl
i-feel-good.nl
vitamine-p.nl
ouderland.nl
sensahealing.nl
relaxenontspan.com
divinewellbeing.nl
ciscabroeke.com
massagepraktijksoest.nl
massage-en-coaching.nl
shiatsusoest.nl
sanctuarysoest.nl
mani-pura.nl
pedicure-praktijk-soest.nl
herenkapsalonimage.nl
ivyhair.nl
studio62.info
autohandelhoning.nl
autothomas.nl
autowonders.nl
carsmit.nl
auto-66.nl
semsautos.nl
autoinkoopservice.nl
garagebeumer.nl
autohandeldallas.nl
sorinautoservice.nl
autoserviceholster.nl
garagereflex.nl
ac-eemland.nl
nleautomotive.nl
autozwaaikom.nl
autowagner.nl
egengines.nl
cf-tuning.nl
ecosetting.com
skayaoffice.nl
develuweautos.nl
autovanduinen.nl
rjautomotive.nl
memobanden.nl
autoedge.nl
autonijkerk.nl
meautoservice.nl
snijdersautobedrijf.nl
dbsautos.nl
autobedrijfvandaatselaar.nl
marcosminis.nl
farboassist.nl
hmcars.nl
cb-baarn.nl
rijbewijscompany.nl
beerenschaap.nl
whynotkids.nl
clematisonline.nl
onlineretouren.nl
penselen.nl
allerlei-versvlees.nl
bestekshop.nl
trukado.nl
kabelnl.nl
thelittleshopofcolours.com
the-candyshop.nl
hairworldshop.nl
stringpickr.com
lookhandgemaakt.nl
vanaltena.eu
accuservicefulmen.nl
dierenoppasamersfoort.nl
leukvooreenfeest.nl
dtfbaas.nl
dtfservice.nl
2hills.nl
1001hebbedingetjes.nl
koopjesfun.com
laliev.nl
johnbardale.com
emroexpress.nl
sportze.nl
polskablue.nl
kersvers-webshop.nl
debreiboerderij.nl
bunnyflop.nl
fourniturengroothandel.nl
bloomss.nl
blaag.nl
museumshop.nl
happy-alpaca.nl
isasbloemen.nl
cafetariasofie-baarn.nl
hairandbeautyonline.com
wareschatten.nl
shabbytreats.com
bkfietsonderdelen.nl
bdevrieshouthandel.nl
personalproducts.nl
zaralou.nl
emfulfilment.nl
goedkope-ansichtkaarten.nl
thuisbyeveline.nl
vuurenfrituur.nl
topledverlichting.nl
amtrade-shop.nl
fotodekbed.nl
glutenvrijevisboer.nl
rhinofloors.nl
modelwereld.eu
villrich.com
thehomezone.nl
wolwinkelelitt.nl
toepascreaties.nl
marker-shop.nl
herbafit.nl
spraytansolutions.nl
paninodipino.nl
lot.amsterdam
levendiguitgever.nl
wouterswebshop.nl
thesplendid.nl
savannahbay.nl
lakshmishop.nl
rigakiswebshop.nl
tafeltenniswinkel.nl
squashwinkel.nl
cocon-utrecht.nl
zahias.nl
mamasmaaltijd.nl
ndiamarkt.com
mulmore.com
temming1en2.nl
souvenirsutrecht.nl
paulvandillen.nl
elans-dierenparadijs.nl
stripwinkelblunder.nl
airbagmodule.nl
descootergarage.nl
garage-bas.nl
trojangarage.nl
autopat.nl
basvanmaanen.nl
presti.nl
recordautoonderdelen.nl
autoverkopenutrecht.net
autoinkooputrecht.com
orangeautomotive.nl
autobedrijfselect.nl
ultimatecarss.nl
clairz.nl
bloemenenmeer.nl
xboxlivekaarten.nl
busselunited.nl
deallerleukstestickers.nl
christelscadeaus.nl
latarifa.nl
darcey-dolls.nl
prooidier.nl
kiteoutlet.eu
uiteigenwerkplaats.nl
vanunenwijnkopers.com
zonnedoeken.nl
all-roundfish.nl
veluwwitgoed.nl
hooglaag-boxspring.nl
rs-dartshop.nl
vandentopmassage.nl
khonkaenthaimassage.nl
noonthaimassage.nl
kirsten-puur.nl
inspire2move.nl
touch-therapie.nl
deaventurijnmassage.nl
highqbeauty.nl
beautysalonbylarissa.nl
sabinamajoor.nl
destralendevlinder.nl
feetaal.nl
sabaithaisemassage.nl
functionalbalance.nl
lightlifebenessere.com
massagepraktijkvincent.nl
samran.nl
sensiviv.nl
togethermassagehilversum.com
standemasseur.nl
qipunt.nl
chamaspawellness.com
intouch-massage.nl
massagepraktijkloosdrecht.nl
stoelmassagehilversum.nl
helendeweldaad.nl
shiatsuhilversum.nl
realisense.nl
yvlo.nl
fysiotherapiesoesterweg.nl
fysiosoesterkwartier.nl
fysio-groen.nl
fitforum.nl
praktijkdegraaff.nl
thefitzone.nl
aandachtsmederij.nl
yvonnecasteleijn.nl
fysiorandwijck.nl
limefysio.com
dierenkliniekvoorpaarden.nl
uttien-vermeer.nl
fysio-brianwijngaarden.nl
uwpraktijkonline.nl
teamworkfysiotherapie.nl
fysiohoevelaken.nl
praktijkparklaan.nl
rjjkeukens.nl
fourseasonsbaarn.nl
bloemenkioskreanca.nl
marjoleinsbloemenboetiek.nl
terratera.nl
botanicabloemen.nl
bloemboetiekdebinnentuin.nl
bloemenfonville.com
fransmelk.nl
bloemenhuishortensius.nl
belvedere-interior.nl
mikazoocreations.nl
whiskyshop.nl
contactcombat.nl
coffiadvocatuur.nl
yourrecruiter.com
mp2feelgood.nl
waarding.nl
keuringportaal.nl
cherif.nu
aquads.nl
vanbijleveldkamperen.nl
euroviewer.nl
derodelopers.com
betsys-wolwinkel.nl
leadquest.nl
glasdeals.nl
glazenwasserijboel.nl
hetboekpunt.nl
dijkma.nl
etro-audio.nl
beadare.com
adamscc.nl
vansteegtuinmachines.nl
kieftwarenhuis.nl
ombouwkliko.nl
incontactbegeleiding.nl
voetreflexnadieh.com
riengthaisemassage.nl
body-boost.nl
human-care.nl
touch-of-nature.nl
rjanap.nl
onderhandenputten.nl
balanspedicure.nl
jbmedischpedicure.nl
susenyoga.nl
pedicora.nl
oldschoolproducts.nl
rakhorstautoservice.nl
reybergclassics.nl
dtsputten.nl
autobedrijfvanbatenburg.nl
parkeersensoreninbouwen.nl
doktertechnics.nl
sbtyres.nl
hazelegerautomotive.nl
lakro.nl
knoppert-motoren.nl
depitstopputten.nl
arjanbrouwer.nl
vanbeekautoservice.nl
fleetforce.nl
autopartsonline.nl
comforttotaal.nl
remschijf.nl
vandenbergparket.nl
eyefashionermelo.nl
lingfa.nl
tapijthalsucces.nl
klimaatsystemen.nl
domburgtrainsupport.nl
bestofbio.nl
ermeloschefrietzaak.nl
kadoschop.nl
draaikom-keramiek.nl
michellewevers.nl
vitalismassage.nl
lannamassage.nl
lotusthaitherapie.nl
laddathaimassages.nl
voetreflexhuizen.nl
kigelia-massagegooi.nl
inbalanshuizen.nl
salondahla.nl
praktijkhooghuizen.nl
haimassagesalon.com
degeaardevoeten.nl
daily-beauty.nl
body-of-light.nl
suikerbos.nl
schoonheidssalonhuizen.nl
elenahilgersom.nl
pierrefauser.nl
purepress.nl
nailart-enjoy.nl
raintechshop.nl
movingtouch.nl
barmentlofysiotherapie.nl
timsoutlet.nl
bynelly.nl
het-cadeautje.nl
swipe-in-closet.nl
seeiq.eu
deboedelwagen.nl
vosijzerhandel.nl
stoerdoen.nl
hopmandaken.nl
bregman-inbouw.nl
modelbouwled.nl
interfacet.nl
justhappyhealthy.nl
paralia.nl
gardenenjoy.nl
eskameubelen.nl
gaafskincare.nl
levenleven.nl
sparkle-cc.nl
klankenbalans.nl
dezalmsensatie.nl
berryswoningstoffering.nl
kikishop.company.site
eniquefeet.nl
samsam-begeleiding.nl
amervoice.nl
massagepraktijkaura.nl
altijdnu.com
mensenmobiliteit.nl
samenlerenwerken.eu
ansbakker.nl
kroesetekstentaal.nl
nnbynina.nl
autorijschoolfirstclass.nl
kattenoppaskeistad.nl
relatietherapieweekend.nl
jansenverbouwingen.nl
dehoenhorst.nl
delaatadvies.nl
proefgeluk.nl
hollandlaundryproducts.nl
nourishandnature.nl
puurjezelfcoaching.nl
compasscommunicatie.nl
leefstijlcoachingamersfoort.nl
leefstijlenbalans.nl
domoticaxl.nl
bernadettedorhout.nl
denhollanderhypnose.nl
ludarte.nl
cesaramersfoort.nl
bakkerijgroenendijk.nl
ferronoptiek.nl
abbysshop.nl
suushaarenzo.nl
stablecoaching.nl
gitaarmaat.nl
craeck.nl
dynamicct.nl
stampland.nl
soulinawellnessmassage.nl
andreadoesburg.nl
mirasound.nl
korencars.nl
marozwembadtechniek.nl
musicair.nl
heuvelzeefdruk.nl
newfigureamersfoort.nl
bdhmedical.nl
planned-it.nl
motorinoscooters.nl
oudijzerophaal.nl
amer-hout.nl
ijzeron.nl
blombuitenleven.nl
mondgezondheidscentrumamersfoort.nl
laurensijzerwaren.nl
garagevandijk.nl
fitness-sr.nl
sartransport.nl
primacom.nl
wijnbergbouw.nl
vertelsenvaarwels.nl
hobbydogs.nl
rtpraktijkhoogland.nl
kinaofashion.nl
stapvoorstapbijafscheid.nl
reinakoelewijn.nl
lefreque.com
yogastudiogreetsierink.nl
zijdenbloemen.nl
creatiefontwikkelen.nl
duze.nl
stressmaster.nl
sneller-fit.nl
littlefae.nl
poppentheatercassiopeia.nl
stilediting.nl
verzuimspecialisten.com
bruintapijt.nl
praktijkgezondestijl.nl
shrimplovers.nl
fruithofdebrand.nl
jeroenkoene.nl
yellow-pm.nl
health4feet.nl
bestoffootball.nl
deherbergnieuwland.nl
vlugonderhoud.nl
bellavenezia.nl
marijederuijter.com
dejongbanket.nl
fmmode.nl
bbtraining.nl
swanderful.nl
dapatti.com
satisvision.nl
amocleaning.nl
glasstrans.nl
taalmateriaal.nl
waagstukken.nl
deurwerk.nl
fabelashbeauty.nl
ilsejobse.nl
kinderopvangleonie.nl
sunmaxzonwering.nl
flaredesign.nl
liftmeister.nl
paardentandartsamersfoort.nl
gtmodels.nl
karperbungalow.nl
bouwbedrijfvbs.nl
odrbaits.nl
polleman.com
lale.nl
gerardvoorburg.nl
hypnotherapie-lifecoaching.nl
dekleinedoerak.nl
gcoaching.org
denizschildersbedrijf.nl
logopediepraktijken-amersfoort.nl
kohlerdiensten.nl
ans-keramiek.nl
marjoleinvandervlies.nl
dogsdesign.nl
dehoutwagen.nl
ronborgdorff.nl
kindertherapiedeceder.nl
idebo.nl
advocaatfamilierechtamersfoort.com
dinilu.nl
beleefbalans.nl
praktijkbeurskensenvanloon.nl
erikfisscher.nl
praktijkmoya.nl
gsoinstallatie.nl
sis-en-sis.com
schildersbedrijfbrandhoff.nl
bsilk.nl
jdmtimmerwerk.nl
graafmarga.nl
mkvloeren.nl
createdbywolf.nl
vofvandusschoten.nl
diamond-drivers.nl
totaalboomzorg.nl
lifefitbygerco.nl
colliexpress.nl
datawerk.nl
schoonderbeekschilderwerken.nl
stylingbym.nl
vathorstmassage.nl
maxspirit.nl
ingenieursbureaulute.nl
lkbouwservice.nl
nice4you.nl
habeas-corpus-pt.nl
hrmworks4u.nl
smartgraphics.nl
healyourheart.nl
xanthiona-jachtservice.com
praktijkmazon.nl
xlvisie.nl
handmadecandles.nl
flinkkindercoaching.nl
bor-heiwegen.nl
yourdetail.nl
bk10.nl
b-beautifulschoonheidssalon.nl
bemotus.nl
advocaatyucel.nl
fysiotherapeutvathorst.nl
accessus.nl
koekadoca.nl
pauw-kindercoaching.nl
proquista.nl
jerrystegelwerken.nl
hulyaisik.nl
vandenhoeksupport.nl
christelmasseert.nl
vanempelenbestratingen.nl
dutchidcleaning.nl
roma-nova.nl
amersfoortsevalleitaxi.nl
tka-klusbedrijf.nl
mvb-ict.nl
waldowbouw.nl
wittemanbouwenadvies.nl
huiswerkhoogland.nl
dyosconnect.nl
tandartsyvelthaak.nl
administratiekantoorsabbe.nl
acupunctuurning.nl
vathorstfietsen.nl
groennatuurlijk.nl
hardeboom.nl
lasat.nl
debrandingpraktijk.nl
tuinenzo.com
vangroeningen.it
wijnenenzo.nl
vanvalkengoedbouw.nl
kroescv.nl
brouwerbouwmanagement.nl
beijdepedicure.com
doornbosaena.nl
delampenman.nl
vankarina.nl
littekensvangoud.com
dickvisser-musicsales.nl
oefentherapiesmit.nl
vanesmobility.nl
dianavandijken.nl
pforprojects.nl
mediationmiddennederland.nl
thijsschouten.com
waals2b.nl
salmconsultancy.nl
elpea.nl
micasazorg.nl
oxygenpackraft.com
sterksamen.nl
npva.nl
keicoatings.nl
mooivanodetta.nl
pimzomer.nl
kitchenrentalcompany.nl
dehorecaopkoper.nl
normned.nl
blokkiln.com
autohuisisselt.nl
teaminfra.nl
debirkt.nl
vanommencoating.nl
koller-transport.nl
eerdermetaal.nl
2cvstore.nl
hagro-verwarming.nl
snap-360.nl
mijnautomakelaar.nl
askaelektrotechniek.nl
turbo-hulp.nl
indoboard.nl
klaverstijntransport.nl
deviszaeck.nl
grandcafedekromme.nl
keizerin.nl
amersfoortbloemen.nl
kleinscharig.nl
albertsetenendrinken.nl
bakkerijvdmeer.nl
fs-schilderwerken.nl
schildersbedrijfgeijtenbeek.nl
beautyloungeamersfoort.nl
""".strip()


def load_blacklist():
    """Laad blacklist: ingebouwde lijst + eventuele known_leads.txt"""
    blacklist = set()
    
    # Ingebouwde historische lijst
    for line in BUILTIN_BLACKLIST.split("\n"):
        domain = line.strip().lower()
        if domain:
            # Normaliseer: verwijder www. prefix
            domain = domain.replace("www.", "")
            blacklist.add(domain)
    
    # Extra bestand als dat bestaat
    if os.path.exists(KNOWN_LEADS_FILE):
        with open(KNOWN_LEADS_FILE, "r") as f:
            for line in f:
                domain = line.strip().lower().replace("www.", "")
                if domain:
                    blacklist.add(domain)
    
    return blacklist


def normalize_domain(url_or_domain):
    """Haal het domein op uit een URL of domeinnaam"""
    if not url_or_domain:
        return ""
    url = url_or_domain.lower().strip()
    if not url.startswith("http"):
        url = "https://" + url
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.replace("www.", "")
        return domain
    except:
        return url_or_domain.lower().replace("www.", "").strip()


def add_to_known_leads(domain):
    """Voeg een domein toe aan known_leads.txt"""
    with open(KNOWN_LEADS_FILE, "a") as f:
        f.write(domain + "\n")


def search_google_maps(stad, branche, aantal=20):
    """
    Zoek bedrijven via Google Maps/Places.
    Geeft lijst van {naam, adres, website, telefoon} terug.
    """
    print(f"\n🔍 Zoeken naar '{branche}' in '{stad}'...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    
    results = []
    
    # Gebruik Google Maps embed search
    query = f"{branche} {stad} Nederland"
    search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}"
    
    try:
        # Alternatief: gebruik DuckDuckGo local search
        ddg_url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}&kl=nl-nl"
        response = requests.get(ddg_url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        
        for result in soup.select(".result")[:aantal * 2]:
            title_el = result.select_one(".result__title")
            url_el = result.select_one(".result__url")
            snippet_el = result.select_one(".result__snippet")
            
            if not title_el:
                continue
                
            naam = title_el.get_text(strip=True)
            website = url_el.get_text(strip=True) if url_el else ""
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""
            
            if website and any(ext in website for ext in [".nl", ".com", ".eu"]):
                results.append({
                    "naam": naam,
                    "website": website,
                    "adres": stad,
                    "branche": branche,
                    "snippet": snippet
                })
        
        print(f"   ✓ {len(results)} resultaten gevonden")
        
    except Exception as e:
        print(f"   ✗ Fout bij zoeken: {e}")
    
    return results[:aantal]


def check_website_quality(url):
    """
    Bezoek de website en beoordeel de kwaliteit.
    Geeft een dict terug met score en wat er beter kan.
    """
    if not url:
        return {"score": "Unknown", "issues": ["Geen website gevonden"], "bereikbaar": False}
    
    if not url.startswith("http"):
        url = "https://" + url
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    issues = []
    score_punten = 0
    
    try:
        response = requests.get(url, headers=headers, timeout=8, allow_redirects=True)
        html = response.text
        soup = BeautifulSoup(html, "html.parser")
        
        # Check 1: Copyright jaar
        copyright_match = re.search(r'©\s*(\d{4})|copyright\s*(\d{4})', html.lower())
        if copyright_match:
            jaar = int(copyright_match.group(1) or copyright_match.group(2))
            if jaar < 2020:
                issues.append(f"Copyright staat nog op {jaar} — site al {datetime.now().year - jaar} jaar niet bijgewerkt")
                score_punten += 2
        
        # Check 2: Geen SSL
        if not url.startswith("https"):
            issues.append("Geen SSL-certificaat (geen https)")
            score_punten += 2
        
        # Check 3: Geen meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if not meta_desc or not meta_desc.get("content"):
            issues.append("Geen meta description — slecht voor SEO")
            score_punten += 1
        
        # Check 4: Geen social media links
        social_links = [a for a in soup.find_all("a", href=True) 
                       if any(s in str(a.get("href", "")).lower() 
                              for s in ["instagram", "facebook", "linkedin", "tiktok"])]
        if not social_links:
            issues.append("Geen social media links op de site")
            score_punten += 1
        
        # Check 5: Weinig tekst (dunne content)
        tekst = soup.get_text()
        woorden = len(tekst.split())
        if woorden < 200:
            issues.append(f"Weinig content op de site ({woorden} woorden) — dunne pagina")
            score_punten += 2
        
        # Check 6: Geen contactformulier of email zichtbaar
        contact_signalen = ["contact", "mail", "email", "bel", "telefoon", "whatsapp"]
        heeft_contact = any(sig in html.lower() for sig in contact_signalen)
        if not heeft_contact:
            issues.append("Geen duidelijke contactmogelijkheid zichtbaar")
            score_punten += 1
        
        # Check 7: Mobiel-check via viewport meta tag
        viewport = soup.find("meta", attrs={"name": "viewport"})
        if not viewport:
            issues.append("Geen viewport meta tag — waarschijnlijk niet mobiel-vriendelijk")
            score_punten += 2
        
        # Check 8: Geen reserveer/bestel knop voor horeca/diensten
        cta_woorden = ["reserveer", "boek", "bestel", "afspraak", "contact", "offerte"]
        heeft_cta = any(w in html.lower() for w in cta_woorden)
        if not heeft_cta:
            issues.append("Geen duidelijke call-to-action (reserveren/boeken/contact)")
            score_punten += 1
        
        # Score bepalen
        if score_punten >= 5:
            score = "High"
        elif score_punten >= 3:
            score = "Medium"
        else:
            score = "Low"
        
        # Email proberen te vinden
        email_match = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
        email = email_match[0] if email_match else ""
        # Filter weg: geen noreply of voorbeeld-emails
        if email and any(x in email.lower() for x in ["noreply", "example", "test"]):
            email = ""
        
        return {
            "score": score,
            "score_punten": score_punten,
            "issues": issues,
            "email": email,
            "bereikbaar": True
        }
        
    except requests.exceptions.SSLError:
        return {
            "score": "High",
            "score_punten": 5,
            "issues": ["SSL-fout — site heeft geen geldig certificaat", "Waarschijnlijk verouderde hosting"],
            "email": "",
            "bereikbaar": True
        }
    except Exception as e:
        return {
            "score": "Unknown",
            "score_punten": 0,
            "issues": [f"Site niet bereikbaar: {str(e)[:50]}"],
            "email": "",
            "bereikbaar": False
        }


def genereer_openingszin(naam, branche, issues):
    """Genereer een gepersonaliseerde openingszin op basis van de gevonden issues"""
    if not issues:
        return f"Ik kwam {naam} tegen en zag dat er mogelijk wat te verbeteren valt aan de online aanwezigheid."
    
    hoofd_issue = issues[0].lower()
    
    if "copyright" in hoofd_issue or "bijgewerkt" in hoofd_issue:
        jaar = re.search(r'\d{4}', hoofd_issue)
        jaar_str = jaar.group() if jaar else "een tijdje geleden"
        return f"Ik kwam {naam} tegen en zag dat de site al uit {jaar_str} stamt — dacht: misschien interessant om eens mee te kijken wat er nu beter kan."
    
    if "social media" in hoofd_issue:
        return f"Ik zocht naar {branche.lower()} in de regio en stuitte op {naam} — viel me op dat jullie nog weinig doen met social media terwijl de basis er al goed uitziet."
    
    if "mobiel" in hoofd_issue or "viewport" in hoofd_issue:
        return f"Ik bekeek de site van {naam} en merkte dat die op mobiel wat minder goed werkt — zonde, want de meeste bezoekers komen tegenwoordig via hun telefoon."
    
    if "call-to-action" in hoofd_issue or "reserveer" in hoofd_issue:
        return f"Ik bekijk regelmatig lokale {branche.lower()}s en zag bij {naam} dat bezoekers eigenlijk niet direct kunnen reserveren of contact opnemen — dat laat klanten weglopen."
    
    if "seo" in hoofd_issue or "meta" in hoofd_issue:
        return f"Ik stuitte op {naam} tijdens een zoektocht naar lokale {branche.lower()}s en zag dat de site in Google wat meer zichtbaar kan worden met een paar kleine aanpassingen."
    
    return f"Ik liep langs {naam} en bekeek daarna de website — zag een aantal dingen die relatief snel beter kunnen en waarmee jullie meer klanten online kunnen binnenhalen."


def run_scraper(stad, branche, aantal, min_score="Medium"):
    """Hoofdfunctie: zoek, filter en beoordeel leads"""
    
    print(f"\n{'='*60}")
    print(f"DuijstMedia Lead Scraper")
    print(f"Stad: {stad} | Branche: {branche} | Aantal: {aantal}")
    print(f"{'='*60}")
    
    # Laad blacklist
    blacklist = load_blacklist()
    print(f"\n📋 Blacklist geladen: {len(blacklist)} bekende bedrijven")
    
    # Zoek bedrijven
    kandidaten = search_google_maps(stad, branche, aantal * 3)  # Meer zoeken dan nodig
    
    if not kandidaten:
        print("\n❌ Geen resultaten gevonden. Probeer een andere branche of stad.")
        return []
    
    # Filter en beoordeel
    print(f"\n🔎 Websites beoordelen...")
    leads = []
    overgeslagen = 0
    
    for bedrijf in kandidaten:
        domain = normalize_domain(bedrijf.get("website", ""))
        
        # Skip als al benaderd
        if domain and domain in blacklist:
            overgeslagen += 1
            continue
        
        if not bedrijf.get("website"):
            continue
        
        # Beoordeel website
        print(f"   Checking: {bedrijf['naam'][:40]}...", end=" ")
        kwaliteit = check_website_quality(bedrijf["website"])
        time.sleep(0.5)  # Beleefd scrapen
        
        # Filter op minimum score
        score_map = {"High": 3, "Medium": 2, "Low": 1, "Unknown": 0}
        if score_map.get(kwaliteit["score"], 0) < score_map.get(min_score, 2):
            print(f"[{kwaliteit['score']} — skip]")
            continue
        
        print(f"[{kwaliteit['score']} ✓]")
        
        # Voeg toe als lead
        openingszin = genereer_openingszin(
            bedrijf["naam"], 
            branche, 
            kwaliteit["issues"]
        )
        
        wat_kan_beter = ". ".join(kwaliteit["issues"][:3]) if kwaliteit["issues"] else "Algemene verbetering mogelijk"
        
        lead = {
            "bedrijfsnaam": bedrijf["naam"],
            "website": bedrijf["website"],
            "locatie": bedrijf.get("adres", stad),
            "branche": branche,
            "email": kwaliteit.get("email", ""),
            "score": kwaliteit["score"],
            "wat_kan_beter": wat_kan_beter,
            "openingszin": openingszin,
            "datum": datetime.now().strftime("%Y-%m-%d")
        }
        
        leads.append(lead)
        
        # Automatisch toevoegen aan known_leads.txt zodat hij volgende keer wordt overgeslagen
        if domain:
            add_to_known_leads(domain)
        
        if len(leads) >= aantal:
            break
    
    print(f"\n✅ Resultaat: {len(leads)} nieuwe leads | {overgeslagen} al eerder benaderd en overgeslagen")
    print(f"📝 {len(leads)} nieuwe domeinen toegevoegd aan known_leads.txt")
    return leads


def exporteer_csv(leads, bestandsnaam=None):
    """Exporteer leads naar CSV"""
    if not leads:
        return
    
    if not bestandsnaam:
        datum = datetime.now().strftime("%Y-%m-%d")
        bestandsnaam = f"DuijstMedia_Leads_{datum}.csv"
    
    velden = ["bedrijfsnaam", "website", "locatie", "branche", "email", "score", "wat_kan_beter", "openingszin", "datum"]
    
    with open(bestandsnaam, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=velden)
        writer.writeheader()
        writer.writerows(leads)
    
    print(f"\n💾 Opgeslagen als: {bestandsnaam}")
    return bestandsnaam


def toon_leads(leads):
    """Print leads netjes in de terminal"""
    if not leads:
        print("\nGeen nieuwe leads gevonden.")
        return
    
    print(f"\n{'='*60}")
    print(f"NIEUWE LEADS — {datetime.now().strftime('%d %B %Y')}")
    print(f"{'='*60}")
    
    for i, lead in enumerate(leads, 1):
        print(f"\n#{i} {lead['bedrijfsnaam']} [{lead['score']}]")
        print(f"   🌐 {lead['website']}")
        if lead['email']:
            print(f"   📧 {lead['email']}")
        print(f"   📍 {lead['locatie']}")
        print(f"   ⚠️  {lead['wat_kan_beter'][:80]}...")
        print(f"   ✉️  {lead['openingszin'][:100]}...")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="DuijstMedia Lead Scraper")
    parser.add_argument("--stad", default="Amersfoort", help="Stad om in te zoeken")
    parser.add_argument("--branche", default="restaurant", help="Branche om te zoeken")
    parser.add_argument("--aantal", type=int, default=10, help="Aantal leads")
    parser.add_argument("--min-score", default="Medium", choices=["High", "Medium", "Low"], help="Minimum kwaliteitsscore")
    parser.add_argument("--csv", action="store_true", help="Exporteer naar CSV")
    
    args = parser.parse_args()
    
    leads = run_scraper(
        stad=args.stad,
        branche=args.branche,
        aantal=args.aantal,
        min_score=args.min_score
    )
    
    toon_leads(leads)
    
    if args.csv:
        exporteer_csv(leads)
