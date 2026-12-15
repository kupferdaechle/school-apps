# Spieldaten "Station Nordlicht – Tod im Eis" (Version 2: Laufwege)
# Codes: Rolle = WORT; aurora-WORT und argus-WORT (alte Server-Karten) schalten ARGUS für 17 bzw. 10 frei

ROLES = [
 dict(n=1, code="sturm-falke", name="Dr. Maren Okafor", job="Stationsleiterin", station="Nordlicht",
  public="Leitet Nordlicht seit drei Jahren. Hat gestern Abend wegen des Generatorausfalls einen strengen Energiesparplan verordnet. Trinkt abends immer Tee aus ihrem Becher „Chefin“.",
  vahl="Vahl hielt sich für den eigentlichen Chef. Vor einer Woche drohte er dir: „Wenn mein Labor nicht mehr Strom bekommt, erzähle ich der Leitstelle von April.“",
  abend=[("19:00","Abendessen. Du bekommst den lauten Streit zwischen Vahl und Koch Wielicki mit."),
         ("20:35","Du liest den Treibstoffbericht aus Kap Frost."),
         ("20:41–20:46","Du schreibst Techniker Larsen: „Alles aus, was nicht heizt oder funkt.“ Er fragt, ob auch die Notentriegelung der Kühlkammer gemeint ist. Du antwortest: „Ja. Nachts geht da keiner rein.“"),
         ("22:15–22:22","Du gehst mit deinem Teebecher in Vahls Büro und forderst, dass er die April-Sache vergisst. Er lacht nur: „Morgen früh geht die Meldung raus, Maren.“ Du gehst wütend und vergisst den Becher."),
         ("22:22–22:42","Wieder in deinem Büro."),
         ("22:42–22:48","In der Küche. Du kochst Tee und wartest auf das Wasser. Gegen 22:45 kommt Brandt herein und holt sich ein Bier."),
         ("22:48","Zurück ins Büro, 23:30 ins Bett.")],
  weiss="Vahl war um 22:22 noch quicklebendig in seinem Büro. In der Küche hast du nichts Auffälliges gehört, nur den Wasserkocher.",
  geheimnis="Im April war Felix Roth (heute im Außencamp Kap Frost) 40 Minuten in der Kühlkammer eingeschlossen, weil der Riegel klemmte. Larsen hat ihn befreit. Du hast den Vorfall nie gemeldet, eine Meldung hätte die Station womöglich geschlossen. Vahl wollte ihn morgen melden. Außerdem stand im Treibstoffbericht „Reichweite 9 Tage“. Du hast trotzdem hart gespart. Und du hast den anderen erzählt, du seist den ganzen Abend in deinem Büro gewesen.",
  ziel="Finde heraus, wer Vahl eingesperrt hat. Halte den Streit um 22:15, den April-Vorfall und deine Anweisung zur Notentriegelung geheim, solange es geht."),

 dict(n=2, code="eis-kompass", name="Piet Larsen", job="Techniker", station="Nordlicht",
  public="Hält die Technik der Station am Laufen. Hat seit dem Generatorausfall kaum geschlafen.",
  vahl="Vahl nannte dich vor allen „unseren Hausmeister“ und schrie dich wegen jeder Kleinigkeit an. Du konntest ihn nicht ausstehen.",
  abend=[("19:00","Abendessen."),
         ("20:41–20:46","Mail von Okafor: „Alles aus, was nicht heizt oder funkt.“ Du fragst zurück: „Auch die Notentriegelung der Kühlkammer?“ Antwort: „Ja. Nachts geht da keiner rein.“"),
         ("21:31","Im Technikraum schaltest du Stromkreis C ab: Labor-Lüftung, Flurkameras, Badge-Leser der Labortrakt-Tür und die Notentriegelung der Kühlkammer."),
         ("21:35–22:33","Generatorraum, ganz im Westen. Reparatur mit Gehörschutz."),
         ("22:33","Dir fehlt ein Keilriemen. Du gehst den ganzen Hauptflur nach Osten zum Lagerraum im Labortrakt. An der Messe sitzt Dahl an der offenen Tür. Vor dem Technikraum steht Torres, und an der Labortrakt-Tür kommt dir Brandt entgegen. Er hat es eilig."),
         ("22:36–22:50","Im Lagerraum, du wühlst in Kisten. Die Tür steht halb offen. Etwa um 22:41 hörst du draußen auf dem Flur ein metallisches „Klack“. Du denkst: irgendeine Tür."),
         ("22:50","Mit dem Keilriemen zurück nach Westen. Unter Vahls Bürotür brennt Licht."),
         ("22:53–00:30","Wieder im Generatorraum.")],
  weiss="Das „Klack“ um 22:41. Brandt kam um 22:35 aus dem Labortrakt. Um 22:44 lief jemand mit Messgeräten am Lagerraum vorbei Richtung Notausgang, wohl Lindqvist. Licht in Vahls Büro um 22:50.",
  geheimnis="Du hast den anderen gesagt, du warst die ganze Nacht im Generatorraum. In Wahrheit warst du von 22:36 bis 22:50 direkt gegenüber der Kühlkammer. Und du hast die Notentriegelung abgeschaltet, obwohl du im April selbst Felix Roth aus der Kühlkammer befreit hast. Okafors Mail hast du noch auf dem Handy.",
  ziel="Finde heraus, wer den Riegel vorgeschoben hat. Niemand soll erfahren, dass du im Labortrakt warst und die Notentriegelung abgeschaltet hast."),

 dict(n=3, code="blau-moewe", name="Ana Ruiz", job="Doktorandin, Projekt KRYO", station="Nordlicht",
  public="Doktorandin bei Vahl. Gilt als brillant und ehrgeizig. Trägt fast immer ihre rote Wollmütze.",
  vahl="Du hast die entscheidende Entdeckung gemacht: ein Bakterium im uralten Eis, das Plastik zersetzt. Vahl gibt die Ergebnisse als seine eigenen aus. Er hat gedroht, dich aus dem Projekt zu werfen, falls du dich beschwerst.",
  abend=[("19:00","Abendessen."),
         ("20:00–22:38","Allein in deinem Zimmer, wütend."),
         ("22:38","Du schreibst deinem Freund Yusuf im Außencamp: „Heute hol ich mir zurück, was mir gehört.“"),
         ("22:39","Du gehst nach Osten. Auf dem Flur kommt dir Pilot Dahl entgegen. Du hast den USB-Stick in der Hand."),
         ("22:40","Im Labortrakt siehst du Vahl mit einer Probenkiste aus dem Bohrkern-Archiv kommen und in die Kühlkammer gehen."),
         ("22:41","Du schiebst den Außenriegel vor. Du weißt: Der rote Notknopf innen öffnet auch den Außenriegel. Er kommt also jederzeit raus, nur eben nicht sofort. Soll er ruhig ein paar Minuten frieren."),
         ("22:43–23:02","Mit deinem Badge in Vahls Büro. Sein Passwort klebt unter der Tastatur. Du kopierst deine Daten auf den Stick und löschst seine Version. Auf dem Schreibtisch steht ein fremder Teebecher mit der Aufschrift „Chefin“."),
         ("23:03","Zurück nach Westen. Bei der Küche kommt dir Koch Wielicki entgegen, er geht Richtung Labortrakt."),
         ("23:15","Nachricht an Yusuf: „Erledigt. Hab ihn kurz eingesperrt, er hat ja den Notknopf 😅“ Dann ins Bett.")],
  weiss="Dahl hat dich um 22:39 gesehen, Wielicki um 23:03. Wielicki ging Richtung Kühlkammer. Hat er den Riegel festgemacht? Und Okafors Becher stand in Vahls Büro.",
  geheimnis="Du hast den Riegel vorgeschoben und bist in sein Büro eingedrungen. Du verstehst nicht, warum er nicht herauskam.",
  ziel="Finde heraus, warum der Notknopf nicht funktioniert hat. Lenk den Verdacht auf andere, die auch auf dem Flur waren. Gestehe nur, wenn es nicht mehr anders geht."),

 dict(n=4, code="frost-anker", name="Jonas Brandt", job="Glaziologe", station="Nordlicht",
  public="Bohrt Eiskerne und rekonstruiert das Klima der letzten 100.000 Jahre. Gilt als Spaßvogel der Station.",
  vahl="Vahl hat vor drei Tagen herausgefunden, dass deine Eiskern-Daten frisiert sind. Er sagte: „Nach dem Winter bist du erledigt, Jonas.“",
  abend=[("19:00","Abendessen."),
         ("21:50–22:25","Im Funkraum, Gespräch mit dem Außencamp Kap Frost. Kim Haller sitzt daneben."),
         ("22:27","Vor der Krankenstation läufst du Vahl in die Arme. Er kommt gerade heraus und will in den Labortrakt: „Ich prüfe jetzt deine Kerne, Jonas. Wir sprechen uns morgen.“"),
         ("22:28–22:35","Du schleichst ins Labor und löschst am Labor-PC deine Rohdaten, bevor Vahl sie vergleichen kann. Gegenüber im Bohrkern-Archiv brennt Licht, dort ist Vahl."),
         ("22:35","Zurück nach Westen. An der Labortrakt-Tür kommt dir Larsen mit seiner Werkzeugkiste entgegen. Vor dem Technikraum steht Torres."),
         ("22:36","In der Messe. Du sagst Haller, du hättest deine Jacke geholt. Ihr spielt Karten."),
         ("22:45–22:49","Du holst ein Bier aus der Küche. Dort steht Okafor und kocht Tee."),
         ("22:49–23:45","Karten in der Messe mit Haller, ab 23:00 auch mit Lindqvist.")],
  weiss="Vahl wollte deine Kerne prüfen und war um 22:28 im Bohrkern-Archiv. Okafor war um 22:45 in der Küche, nur einen Raum vom Labortrakt entfernt. Larsen ging um 22:35 in den Labortrakt, Torres stand vor dem Technikraum.",
  geheimnis="Deine Datenfälschung, und dass du von 22:28 bis 22:35 im Labor warst. Lindqvist hat dir bei der Fälschung geholfen. Letzte Woche hast du Wielicki aus Spaß fünf Minuten in die Kühlkammer gesperrt.",
  ziel="Bleib aus dem Verdacht heraus und schütze dein Geheimnis. Finde heraus, wer es war."),

 dict(n=5, code="nord-lampe", name="Dr. Lea Sommer", job="Stationsärztin", station="Nordlicht",
  public="Stationsärztin. Hat heute Morgen Vahls Leiche untersucht.",
  vahl="Vahl hat ein Herzleiden. Vor der Expedition hat er dich gedrängt, ihn trotzdem „voll tauglich“ zu schreiben. Du hast unterschrieben.",
  abend=[("19:00","Abendessen."),
         ("21:00–22:52","Inventur in der Krankenstation."),
         ("22:24","Vahl holt seine Herztabletten. Er sagt: „Ich muss noch ins Archiv und in die Kühlkammer, dann ins Bett.“"),
         ("22:52–22:55","Du bringst Blutproben ins Probenlager neben der Kühlkammer. An Vahls Bürotür brennt Licht, drinnen hörst du Tippen. Du denkst: Vahl arbeitet noch. Der Riegel der Kühlkammer ist zu, wie meistens."),
         ("22:55","Zurück in die Krankenstation, 23:15 ins Bett.")],
  weiss="Untersuchung am Morgen: erfroren, Todeszeit etwa 23:00 bis 01:00 Uhr. Kratzspuren innen an der Tür, verletzte Hände. Im hinteren Flur lag eine frische, selbstgedrehte Zigarettenkippe. Und um 22:52 saß jemand in Vahls Büro.",
  geheimnis="Das gefälschte Attest. Mit einem gesunden Herzen hätte Vahl in der Kälte wohl deutlich länger durchgehalten.",
  ziel="Hilf, den Fall aufzuklären. Aber niemand darf von dem Attest erfahren."),

 dict(n=6, code="schnee-kessel", name="Tomasz Wielicki", job="Koch", station="Nordlicht",
  public="Koch und gute Seele der Station. Hat gestern beim Abendessen laut mit Vahl gestritten und Vahl heute Morgen gefunden.",
  vahl="Vahl wollte Extra-Portionen für „sein Team“. Du hast vor allen gerufen: „Noch ein Wort, und ich sperr dich zu deinem Eis!“ Das bereust du jetzt bitter.",
  abend=[("19:00","Der Streit beim Abendessen."),
         ("20:00–22:30","Küche aufräumen."),
         ("22:30–23:02","In deinem Zimmer."),
         ("23:03","Du gehst nach Osten. Bei der Küche kommt dir Ana Ruiz entgegen, aus Richtung Labortrakt. Sie wirkt gehetzt."),
         ("23:06","Heimlich eine selbstgedrehte Zigarette im hinteren Flur (Rauchverbot!). Dumpfes Klopfen aus der Kühlkammer. Du denkst an Brandts Streich von letzter Woche, rufst „Netter Versuch, Jonas!“ und gehst."),
         ("23:10","Zurück ins Zimmer."),
         ("07:10","Du willst Butter holen. Der Außenriegel ist zu. Du öffnest, Vahl liegt am Boden. Neben ihm eine Probenkiste mit der Aufschrift „Brandt – Kern 7–12“.")],
  weiss="Ana kam dir um 23:03 aus dem Labortrakt entgegen. Die Probenkiste trug Brandts Namen.",
  geheimnis="Du warst um 23:06 an der Kühlkammer, hast das Klopfen gehört und geraucht. Die Kippe im hinteren Flur ist deine.",
  ziel="Finde heraus, wer ihn eingesperrt hat. Dein Streit beim Essen und deine Drohung machen dich verdächtig."),

 dict(n=7, code="wind-feder", name="Sanna Lindqvist", job="Meteorologin", station="Nordlicht",
  public="Misst Wind, Temperatur und Schnee. Macht jeden Abend eine Messrunde, raus über den Notausgang im Labortrakt.",
  vahl="Du fandest ihn arrogant, aber eigentlich war er dir egal.",
  abend=[("19:00","Abendessen."),
         ("20:00–22:43","Im Wetterbüro."),
         ("22:43–22:45","Mit den Messgeräten durch den Labortrakt zum Notausgang. Im Lagerraum wühlt Larsen in Kisten. Unter Vahls Bürotür brennt Licht. Der Riegel der Kühlkammer ist zu, wie fast immer, wenn keiner drin ist."),
         ("22:45–22:55","Messrunde draußen im Sturm. Um 22:50 siehst du Licht in Vahls Bürofenster und machst ein Foto für das Wetterprotokoll."),
         ("22:56","Durch den Notausgang zurück ins Wetterbüro."),
         ("23:00–23:45","Karten in der Messe mit Brandt und Haller.")],
  weiss="Um 22:44 war der Riegel der Kühlkammer schon zu. Larsen war im Lagerraum, obwohl er angeblich im Generatorraum war.",
  geheimnis="Du hast Brandt die Wetterdaten geliefert, mit denen er seine Eiskern-Daten frisiert hat.",
  ziel="Hilf bei der Aufklärung. Schütze Brandt und dich selbst."),

 dict(n=8, code="funk-kristall", name="Kim Haller", job="Funkerin und IT", station="Nordlicht",
  public="Funkerin und IT-Verantwortliche. Durch ihren Funkraum läuft jedes Gespräch, das die Station verlässt.",
  vahl="Vahl hat gedroht, dich „nach dem Winter ersetzen zu lassen“, weil sein Satellitentelefon ständig abbrach.",
  abend=[("19:00","Abendessen."),
         ("21:15","Vahl telefoniert über Satellit mit dem Geldgeber. Du hörst heimlich mit. Das ist streng verboten."),
         ("21:50–22:25","Brandt funkt mit Kap Frost, du sitzt daneben."),
         ("22:30","In die Messe. Dahl liest an der offenen Tür."),
         ("22:34","Durch die offene Tür siehst du Larsen Richtung Labortrakt gehen."),
         ("22:36","Brandt kommt endlich. „Jacke geholt“, sagt er. Ihr spielt Karten. 22:45–22:49 holt er ein Bier."),
         ("22:50–22:52","Du schaust kurz im Funkraum nach einem Wetterfax. Auf dem Flur kommt Larsen mit einem Keilriemen aus dem Osten zurück."),
         ("23:00–23:45","Karten mit Brandt und Lindqvist.")],
  weiss="Im Telefonat sagte Vahl: „Ruiz fliegt mit dem nächsten Flug raus. Die Entdeckung veröffentliche ich allein.“ Brandt war von 22:25 bis 22:36 verschwunden. Larsen lief um 22:34 nach Osten und um 22:51 zurück.",
  geheimnis="Du hast illegal mitgehört. Wenn das herauskommt, verlierst du deinen Job.",
  ziel="Finde den Täter. Entscheide, ob und wann du dein Wissen preisgibst."),

 dict(n=9, code="propeller-stern", name="Erik Dahl", job="Pilot", station="Nordlicht",
  public="Pilot der Versorgungsmaschine, sitzt wegen des Sturms fest. Dreht sich ständig eigene Zigaretten.",
  vahl="Vahl schuldet dir 3.000 € für einen Charterflug. Gestern Mittag hast du ihn angeschrien: „Zahl endlich, oder du kannst nach Hause laufen!“",
  abend=[("19:00","Abendessen."),
         ("20:00–22:38","In der Messe an der offenen Tür, mit einem Buch."),
         ("22:34","Larsen geht mit Werkzeugkiste Richtung Labortrakt."),
         ("22:38","Du gehst ins Zimmer und ziehst die Messetür hinter dir zu, es zieht. Auf dem Flur kommt dir Ana Ruiz entgegen, Richtung Osten. Sie hält einen USB-Stick in der Hand."),
         ("22:40","In deinem Zimmer. Allein, niemand kann das bestätigen.")],
  weiss="Larsen um 22:34 Richtung Labortrakt, Ana um 22:39 Richtung Labortrakt. In deinem Flugauftrag steht seit gestern ein neuer Passagier: „A. Ruiz – Rückflug, Projektende (Anweisung Dr. Vahl)“.",
  geheimnis="Deine Drohung wegen des Geldes. Und deine Zigaretten sehen genauso aus wie die Kippe, über die alle reden. Du warst es nicht, aber wer glaubt dir das?",
  ziel="Du bist der Außenseiter. Finde den wahren Täter, bevor man dich beschuldigt."),

 dict(n=10, code="linse-nebel", name="Mila Torres", job="Dokumentarfilmerin", station="Nordlicht",
  public="Dreht einen Dokumentarfilm über Vahl und das Projekt KRYO. Hatte eine Zeitraffer-Kamera im Flur vor dem Technikraum.",
  vahl="Der Film sollte Vahl als genialen Forscher zeigen. Je länger du hier bist, desto mehr glaubst du: Die echte Geschichte ist eine andere.",
  abend=[("19:45","Während Vahl in der Messe sitzt, liest du in seinem Büro heimlich seine Mails."),
         ("21:31","Deine Flurkamera geht aus. Das letzte Bild zeigt Larsen vor dem Technikraum."),
         ("22:33–22:37","Du gehst zum Technikraum, um nachzusehen, warum die Kamera aus ist. Abgeschlossen. Um 22:35 kommt Brandt aus dem Labortrakt und eilt Richtung Messe. Um 22:36 siehst du Larsen im Lagerraum verschwinden."),
         ("22:37–24:00","Schnitt in deinem Zimmer, mit Kopfhörern."),
         ("07:30","Du filmst den Tatort. In Vahls Büro steht ein Becher mit der Aufschrift „Chefin“.")],
  weiss="Mail-Entwurf in Vahls Postfach: „Meldung Sicherheitsvorfall Kühlkammer April – von Stationsleitung vertuscht“, noch nicht abgeschickt. Brandt um 22:35 aus dem Labortrakt, Larsen um 22:36 im Labortrakt. Okafors Becher in Vahls Büro.",
  geheimnis="Du hast heimlich Vahls Mails gelesen. Und du warst um 22:33–22:37 selbst kurz vor dem Labortrakt, allein.",
  ziel="Finde die wahre Geschichte. Sie könnte dein Film werden."),

 dict(n=11, code="gletscher-uhr", name="Prof. Ruben Achterberg", job="Leiter Außencamp Kap Frost", station="Kap Frost",
  public="Leitet das Bohrcamp Kap Frost, 12 km von Nordlicht entfernt. Kennt Vahl seit dem Studium.",
  vahl="Erst Freunde, dann Rivalen. Das Projekt KRYO hätte eigentlich deins werden sollen.",
  abend=[("22:30–22:33","Vahl funkt dich über sein Handfunkgerät an: „Bin im Archiv, hol Brandts Kerne, dann ab in die Kühlkammer. Morgen platzt die Bombe. Und Maren ist auch fällig, die war eben bei mir.“"),
         ("23:00","Bett.")],
  weiss="Vahls letzter Funkspruch. Um 22:33 war er im Bohrkern-Archiv und wollte danach in die Kühlkammer. Er hatte Streit mit Brandt und mit Okafor.",
  geheimnis="Vahl hat dir gestern geschrieben: Sobald Ana Ruiz weg ist, darfst du Co-Autor der großen Veröffentlichung werden. Du hast zugesagt.",
  ziel="Finde heraus, was auf Nordlicht passiert ist. Und wer bekommt jetzt KRYO? Vielleicht du."),

 dict(n=12, code="antenne-mond", name="Nele Baumann", job="Funkerin Kap Frost", station="Kap Frost",
  public="Funkerin im Außencamp. Führt das Funkprotokoll.",
  vahl="Du kanntest Vahl nur von seinen unfreundlichen Funksprüchen.",
  abend=[("21:50–22:25","Funkgespräch mit Jonas Brandt auf Nordlicht."),
         ("22:30–22:33","Vahl funkt Prof. Achterberg an, per Handfunkgerät."),
         ("23:30","Bett.")],
  weiss="Brandt war bis 22:25 am Funk. Er klang panisch und fragte, ob man „Rohdaten vom Labor-PC endgültig löschen“ könne.",
  geheimnis="Du bist mit Brandt befreundet und hast versprochen, niemandem vom Inhalt des Gesprächs zu erzählen.",
  ziel="Hilf Nordlicht bei der Aufklärung. Entscheide, ob du Brandts Geheimnis schützt."),

 dict(n=13, code="robbe-licht", name="Yusuf Demir", job="Doktorand Kap Frost", station="Kap Frost",
  public="Doktorand im Außencamp. Bester Freund von Ana Ruiz auf Nordlicht.",
  vahl="Ana hat dir oft erzählt, wie Vahl sie ausnutzt. Du hast ihn dafür verachtet.",
  abend=[("22:38","Nachricht von Ana: „Heute hol ich mir zurück, was mir gehört.“"),
         ("23:15","Nachricht von Ana: „Erledigt. Hab ihn kurz eingesperrt, er hat ja den Notknopf 😅“ Du hast schon geschlafen.")],
  weiss="Die beiden Nachrichten von Ana.",
  geheimnis="Genau diese Nachrichten. Du glaubst nicht, dass Ana jemanden töten würde. Und „kurz eingesperrt“ heißt ja nicht, dass sie den Riegel die ganze Nacht zugelassen hat.",
  ziel="Schütze Ana. Aber finde heraus, was wirklich passiert ist."),

 dict(n=14, code="schalter-wal", name="Dr. Ines Kowalski", job="Ingenieurin Kap Frost", station="Kap Frost",
  public="Ingenieurin. Hat die Technik beider Stationen geplant und gebaut.",
  vahl="Vahl hielt Technik für Nebensache. Ihr hattet kaum miteinander zu tun.",
  abend=[("20:00–23:00","Werkstatt im Camp, Reparatur am Bohrgerät.")],
  weiss="Der rote Notknopf in der Kühlkammer öffnet auch den Außenriegel, aber nur mit Strom aus Stromkreis C. Am selben Kreis hängt der Badge-Leser der Labortrakt-Tür. Ist C aus, kann jeder unbemerkt in den Labortrakt, und von innen kommt niemand aus der Kühlkammer. Im März hast du Okafor schriftlich gewarnt: „Stromkreis C darf niemals komplett abgeschaltet werden.“",
  geheimnis="Eine mechanische Notöffnung hast du aus Kostengründen weggelassen. Der Konstruktionsfehler ist deiner.",
  ziel="Erkläre, wie die Technik funktioniert, ohne dass dein Konstruktionsfehler auffällt."),

 dict(n=15, code="fass-polar", name="Felix Roth", job="Logistiker Kap Frost", station="Kap Frost",
  public="Logistiker. Plant Treibstoff und Vorräte für beide Stationen.",
  vahl="Vahl hat sich nie um die Logistik gekümmert, wollte aber immer mehr Strom.",
  abend=[("20:30","Du schickst Nordlicht den Treibstoffbericht: Reichweite 9 Tage."),
         ("21:00–23:00","Lagerkontrolle im Camp.")],
  weiss="Der Treibstoff auf Nordlicht reichte gestern noch für 9 Tage. Kein Grund, Sicherheitssysteme abzuschalten.",
  geheimnis="Im April warst du 40 Minuten in der Kühlkammer von Nordlicht eingeschlossen. Okafor bat dich zu schweigen. Dafür bekommst du nächste Saison die Leitung von Kap Frost.",
  ziel="Hilf bei der Aufklärung. Ob du den April-Vorfall erzählst, entscheidest du."),

 dict(n=16, code="puls-flocke", name="Hanna Sörensen", job="Sanitäterin Kap Frost", station="Kap Frost",
  public="Sanitäterin im Außencamp. War früher schon mit Vahl auf Expedition.",
  vahl="2021 wart ihr zusammen in Grönland. Er war charmant, aber rücksichtslos.",
  abend=[("20:00–23:00","Sanitätscontainer, Bestandskontrolle.")],
  weiss="Vahl hatte 2021 schwere Herzrhythmusstörungen. Dass ihn jemand „voll tauglich“ geschrieben hat, ist für dich unvorstellbar. In großer Kälte versagt ein krankes Herz viel schneller.",
  geheimnis="Du hast seine Herzprobleme 2021 selbst nicht gemeldet, obwohl du es hättest tun müssen.",
  ziel="Finde heraus, wer Vahl tauglich geschrieben hat, und hilf Nordlicht."),

 dict(n=17, code="kamera-fuchs", name="Leon Mbeki", job="Praktikant Kap Frost", station="Kap Frost",
  public="Praktikant im Außencamp. Großer Bewunderer von Dr. Vahl.",
  vahl="Für dich war Vahl ein Held der Wissenschaft.",
  abend=[("22:00–23:15","Im Funkcontainer. Der Monitor zeigt die Außenkamera von Nordlicht: Notausgang und Nordseite des Labortrakts."),
         ("22:45","Eine dunkle Gestalt kommt aus dem Notausgang und verschwindet im Sturm."),
         ("22:56","Eine Gestalt geht durch den Notausgang wieder hinein."),
         ("23:06","Hinter dem Fenster des Notausgangs glimmt kurz ein kleines Licht.")],
  weiss="Die Gestalt am Notausgang (22:45 und 22:56) und das Glimmen um 23:06.",
  geheimnis="Du hast Vahl heimlich Gerüchte zugesteckt, auch dass Brandt seine Daten fälscht. Ohne dich hätte Vahl es nie erfahren.",
  ziel="Finde heraus, wer die Gestalt war, und rette Vahls Ruf."),
]

ARGUS = [
 ("21:31","Stromkreis C AUS (Labor-Lüftung, Flurkameras, Badge-Leser Labortrakt-Tür, Notentriegelung Kühlkammer). Bediener: P. Larsen"),
 ("21:31–07:00","Badge-Leser Labortrakt-Tür: ohne Strom, keine Einträge"),
 ("22:29","Labor-PC: Anmeldung J. Brandt"),
 ("22:33","Labor-PC: Ordner „Kern7-12_roh“ gelöscht"),
 ("22:30–22:33","Handfunkgerät Dr. Vahl → Kap Frost, Standort Bohrkern-Archiv"),
 ("22:33","Generatorraum: Tür geöffnet"),
 ("22:43","Büro Dr. Vahl (eigener Akku-Leser): Badge A. Ruiz"),
 ("22:44","Laptop Dr. Vahl: Anmeldung, Passwort korrekt. 22:46 USB-Gerät, 2,3 GB kopiert"),
 ("22:47","Kühlkammer: Notknopf innen gedrückt. Keine Reaktion (Stromkreis C aus)"),
 ("22:49 · 22:52 · 22:58","Kühlkammer: Notknopf innen gedrückt. Keine Reaktion"),
 ("22:53","Generatorraum: Tür geöffnet"),
 ("23:01","Laptop Dr. Vahl: Ordner „KRYO_final“ gelöscht. 23:02 Büro-Tür geschlossen"),
 ("07:10","Kühlkammer: Tür geöffnet"),
]

# Neue Infos, sobald ARGUS online ist (Lehrkraft schaltet frei).
# Jede Rolle hat Bausteine (text, ab, bis): Ein Baustein gilt, wenn die Zahl der
# Mitspielenden n zwischen ab und bis liegt (None = keine Grenze). Die Bausteine,
# die gelten, werden der Reihe nach aneinandergehängt; jeder bringt sein eigenes
# Leerzeichen oder seinen Zeilenumbruch am Anfang mit. So landen Hinweise von
# Rollen, die nicht mitspielen, bei Rollen, die mitspielen (besetzung.py).
UPD = {
 1: dict(teile=[
     ("Die Leitstelle schreibt dir privat: „Dr. Kowalski meldet, sie habe Sie im März vor einer Abschaltung von Stromkreis C gewarnt. Stimmt das?“ Ja, du hattest mit „Zur Kenntnis genommen“ geantwortet.", 14, None),
     ("In deinem Postfach findest du Kowalskis Warnung aus dem März: „Stromkreis C darf niemals komplett abgeschaltet werden, der Notknopf der Kühlkammer hängt daran.“ Du hattest mit „Zur Kenntnis genommen“ geantwortet.", None, 13),
     (" Im Protokoll siehst du: Vahl hat ab 22:47 viermal den Notknopf gedrückt. Um 22:47 standest du in der Küche, nur etwa 30 Meter entfernt.", None, None)],
     ziel="Gestehst du die Anordnung zur Abschaltung? Und erklärst du, warum dein Becher in Vahls Büro stand?"),
 2: dict(teile=[
     ("Das Protokoll verrät dich: Generatorraum-Tür um 22:33 und 22:53. Alle können sehen, dass du 20 Minuten weg warst. Ab 22:47 hat Vahl den Notknopf gedrückt, keine 10 Meter von dir entfernt, und du hattest den Strom abgeschaltet. Okafors Mail ist noch auf deinem Handy.", None, None)],
     ziel="Erkläre, was du im Lagerraum wolltest. Das „Klack“ um 22:41 könnte entscheidend sein. Zeigst du Okafors Mail?"),
 3: dict(teile=[
     ("Der Notknopf hatte seit 21:31 keinen Strom. Vahl hat ab 22:47 immer wieder gedrückt. Da saßt du zwei Türen weiter an seinem Laptop und hast nichts gehört.", None, None)],
     ziel="Das Protokoll zeigt deinen Badge um 22:43. Aber beweist es, dass du den Riegel vorgeschoben hast? Wer war außer dir noch im Labortrakt?"),
 4: dict(teile=[
     ("Das Protokoll verrät deine Anmeldung am Labor-PC um 22:29 und die gelöschten Rohdaten.", None, None),
     (" Jetzt wissen alle, dass du um 22:30 im Labortrakt warst, als Vahl im Archiv war.", 11, None),
     (" Und das Funkarchiv ist wieder lesbar. Vahl um 22:30 an Kap Frost: „Bin im Archiv, hol Brandts Kerne, dann ab in die Kühlkammer. Morgen platzt die Bombe. Und Maren ist auch fällig, die war eben bei mir.“", None, 10)],
     ziel="Beweise, dass du um 22:36 in der Messe warst und der Riegel später zuging. Wer kann das bestätigen?"),
 5: dict(teile=[
     ("Die Leitstelle verlangt Vahls Gesundheitsakte. Darin liegt dein Attest.", None, None),
     (" Die Sanitäterin Hanna Sörensen aus Kap Frost fragt, wer Vahl „tauglich“ geschrieben hat.", 16, None),
     (" Eine Sanitäterin, die 2021 mit Vahl unterwegs war, meldet schwere Herzrhythmusstörungen und fragt, wer ihn tauglich geschrieben hat.", None, 15),
     (" Und im Protokoll siehst du: Um 22:52, als du am Büro „Vahl tippen“ hörtest, drückte Vahl in der Kühlkammer den Notknopf. Wer saß dann in seinem Büro?", None, None)],
     ziel="Korrigiere deine Aussage über 22:52. Gestehst du das Attest?"),
 6: dict(teile=[
     ("Das Protokoll zeigt: Vahl hat zuletzt um 22:58 den Notknopf gedrückt. Um 23:06 hast du das Klopfen gehört. Er hat also noch gelebt. Hättest du den Riegel geöffnet, wäre er wahrscheinlich gerettet worden. Aber das Protokoll zeigt auch: Der Riegel war schon um 22:47 zu, lange bevor du kamst.", None, None)],
     ziel="Sagst du den anderen, was du gehört hast? Bist du schuld, obwohl du ihn nicht eingesperrt hast?"),
 7: dict(teile=[
     ("Du vergrößerst dein Foto von 22:50. Im Fenster von Vahls Büro sitzt jemand am Schreibtisch, mit einer roten Wollmütze. Vahl war es nicht. Um diese Zeit drückte er schon den Notknopf.", None, None)],
     ziel="Bring das Foto ins Spiel. Und kläre, ob Larsen den Riegel vor 22:44 vorgeschoben haben könnte."),
 8: dict(teile=[
     ("Die IT läuft wieder, du hast Zugriff auf alle Mails der Station:", 13, None),
     ("Die IT läuft wieder, du hast Zugriff auf alle Mails und Nachrichten:", None, 12),
     ("\n• Okafor an Larsen, 20:41: „Alles aus, was nicht heizt oder funkt.“\n• Larsen an Okafor, 20:44: „Auch die Notentriegelung Kühlkammer?“\n• Okafor an Larsen, 20:46: „Ja. Nachts geht da keiner rein.“", None, None),
     ("\n• Kap Frost an Okafor, 20:30: Treibstoffbericht „Reichweite 9 Tage“, von Okafor geöffnet um 20:35.", None, 8),
     ("\n• Entwurf in Vahls Postfach, noch nicht abgeschickt: „Meldung Sicherheitsvorfall Kühlkammer April – von Stationsleitung vertuscht“.\n• Ältere Mail in Vahls Postfach: Im April war ein Logistiker 40 Minuten in der Kühlkammer eingeschlossen. Okafor bat ihn zu schweigen.", None, 9),
     ("\nAußerdem schickte Ana Ruiz um 22:38 und 23:15 Nachrichten an Y. Demir in Kap Frost. Der Inhalt ist verschlüsselt.", 13, None),
     ("\n• Ana Ruiz an Y. Demir, 22:38: „Heute hol ich mir zurück, was mir gehört.“\n• Ana Ruiz an Y. Demir, 23:15: „Erledigt. Hab ihn kurz eingesperrt, er hat ja den Notknopf 😅“", None, 12)],
     ziel="Was machst du mit diesem Wissen? Wenn du es zeigst, fragen alle, was du sonst noch mitliest."),
 9: dict(teile=[
     ("Die Leitstelle meldet: Vahl hat dir gestern Nachmittag die 3.000 € überwiesen. Dein Geldmotiv ist weg.", None, None),
     (" Die Kippe bleibt ein Problem. Aber Kap Frost hat auf der Außenkamera um 23:06 ein Glimmen am Notausgang gesehen, und das war nicht deins: Da lagst du längst im Bett.", 11, None),
     (" Und als Pilot rechnest du den Treibstoffbericht nach: Reichweite 9 Tage. Die Notabschaltung von Stromkreis C war völlig übertrieben.", None, 14)],
     ziel="Wasch deinen Namen rein. Wer außer dir dreht sich Zigaretten?"),
 10: dict(teile=[
     ("Die Speicherkarte deiner Kamera: Die letzten Bilder vor 21:31 zeigen Larsen. Er steht zwei Minuten vor dem Technikraum, schaut aufs Handy und schüttelt den Kopf, bevor er hineingeht.", None, None),
     (" Er hat gezögert.", 15, None),
     (" In Vahls Mails findest du außerdem: Im April war ein Logistiker 40 Minuten in der Kühlkammer eingeschlossen. Okafor bat ihn zu schweigen.", None, 14)],
     ziel="Du hast die Story. Wem erzählst du was, und wann?"),
 11: dict(teile=[
     ("Die Leitstelle teilt mit: Wegen Vahls Tod geht das Projekt KRYO an dich. Sie fragt, ob du von Vahls Plan wusstest, Anas Ergebnisse allein zu veröffentlichen. Deine Zusage als Co-Autor steht in Vahls Mail.", None, None)],
     ziel="Gestehst du, dass du mitgemacht hättest? Und hilf Nordlicht: Vahl war um 22:33 noch im Archiv."),
 12: dict(teile=[
     ("Im Funkprotokoll entdeckst du vier automatische Signale von Nordlicht zwischen 22:47 und 22:58: „K-KAMMER NOTRUF – KEINE VERBINDUNG“. Du hast sie für Sturmstörungen gehalten und gelöscht.", None, None)],
     ziel="Sagst du Nordlicht, dass du die Notrufe gelöscht hast?"),
 13: dict(teile=[
     ("Heute um 07:30 schreibt Ana dir: „Yusuf, ich hab ihn nicht umgebracht!! Der Knopf hätte funktionieren müssen. Was soll ich tun?“", None, None)],
     ziel="Rätst du Ana über Funk zu gestehen? Oder schützt du sie weiter?"),
 14: dict(teile=[
     ("Das Protokoll bestätigt: Stromkreis C war ab 21:31 aus, der Badge-Leser der Labortrakt-Tür also auch. Jeder konnte unbemerkt hinein. Okafor hatte deine Warnung aus dem März mit „Zur Kenntnis genommen“ beantwortet. Du hast die Mail noch.", None, None)],
     ziel="Zeigst du die Mail? Dann fragt vielleicht jemand, warum es keine mechanische Notöffnung gab."),
 15: dict(teile=[
     ("Die Lesebestätigung zeigt: Okafor hat den Treibstoffbericht („Reichweite 9 Tage“) um 20:35 geöffnet, sechs Minuten vor ihrer Sparanordnung.", None, None)],
     ziel="Erzählst du jetzt vom April? Damit verlierst du die versprochene Leitung von Kap Frost."),
 16: dict(teile=[
     ("Die Leitstelle schickt dir Vahls Akte. Das Attest „voll tauglich“ hat Dr. Lea Sommer unterschrieben.", None, None)],
     ziel="Konfrontierst du Sommer über Funk? Und gibst du zu, dass du 2021 selbst geschwiegen hast?"),
 17: dict(teile=[
     ("Du spulst die Aufzeichnung zurück. Die Gestalt um 22:45 und 22:56 trägt ein Messgerät, das war die Meteorologin. Um 22:50 leuchtet Vahls Bürofenster, am Schreibtisch sitzt jemand mit roter Mütze. Das Glimmen um 23:06 sieht aus wie eine Zigarette.", None, None)],
     ziel="Gib die Hinweise per Funk an Nordlicht weiter."),
}

# Aussagen von Nordlicht-Personen, die bei kleinen Gruppen nicht mitspielen.
# Es gibt sie in der Geschichte trotzdem; was sie ehrlich erzählen würden, steht
# dann für alle unter „Personen“ (ohne ihr Geheimnis).
AUSSAGEN = {
 9: "Ich saß bis 22:38 in der Messe an der offenen Tür und habe gelesen. Um 22:34 ging Larsen mit seiner Werkzeugkiste Richtung Labortrakt. Um 22:38 bin ich in mein Zimmer gegangen und habe die Messetür hinter mir zugezogen, es zog. Auf dem Flur kam mir Ana Ruiz entgegen, Richtung Osten. Sie hatte einen USB-Stick in der Hand. Danach war ich allein in meinem Zimmer. Übrigens steht in meinem Flugauftrag seit gestern ein neuer Passagier: „A. Ruiz – Rückflug, Projektende (Anweisung Dr. Vahl)“.",
 10: "Meine Flurkamera ging um 21:31 aus, das letzte Bild zeigt Larsen vor dem Technikraum. Um 22:33 bin ich zum Technikraum, um nachzusehen. Abgeschlossen. Um 22:35 kam Brandt aus dem Labortrakt und eilte Richtung Messe, um 22:36 sah ich Larsen im Lagerraum verschwinden. Ab 22:37 habe ich in meinem Zimmer mit Kopfhörern Filmmaterial geschnitten. Heute Morgen um 07:30 habe ich den Tatort gefilmt: In Vahls Büro stand ein Becher mit der Aufschrift „Chefin“.",
}

# Ethik-Beobachtung ab 18 Personen: spielt keine Figur, beobachtet und schreibt mit.
# Nummern 18–25 kommen in dieser Reihenfolge dazu. personen = Rollennummern.
BEOB_AUFTRAG = ("Du spielst keine Figur. Du beobachtest das Rollenspiel mit den Augen der Ethik und schreibst mit, "
                "ohne dich einzumischen. Du darfst überall zuhören, aber du verrätst nichts und beschuldigst niemanden. "
                "Notiere Beispiele mit Uhrzeit oder wörtlichem Zitat auf deinem Beobachtungsbogen.")
BEOB_UPD = ("ARGUS ist wieder online, alle kennen jetzt das Protokoll. Jetzt zeigt sich, wer bei seiner Version bleibt "
            "und wer etwas zugibt.")
BEOB_UPD_ZIEL = ("Notiere für jede deiner Personen: Was gibt sie jetzt zu? Was verschweigt sie weiter? "
                 "Wem gibt sie die Schuld?")
BEOB_ZIEL = ("Stell in der Diskussion deine Beobachtungen vor: Wer hat Verantwortung übernommen, wer hat sie "
             "abgeschoben? Nenne für jede deiner Personen ein Beispiel.")
BEOBACHTER = [
 dict(n=18, code="eulen-blick", thema="Befehl und Gehorsam", station="Nordlicht", personen=[1, 2],
      fragen=["Wer gibt Anweisungen, wer führt sie aus? Wer hätte widersprechen können?",
              "Schiebt jemand die Verantwortung weiter („Ich habe nur …“, „Das war ihre Anweisung“)?",
              "Wer gibt etwas zu, bevor er muss?"]),
 dict(n=19, code="lupen-tundra", thema="Tun und Unterlassen", station="Nordlicht", personen=[3, 6],
      fragen=["Wer hat etwas getan, wer hat etwas nicht getan?",
              "Wie reden die beiden über ihre Absichten („nur kurz“, „ich dachte, das ist ein Streich“)?",
              "Wird jemand zu Unrecht verdächtigt? Wie wehrt er sich?"]),
 dict(n=20, code="waage-krill", thema="Fehler im System", station="Kap Frost", personen=[12, 14, 15],
      fragen=["Wer gibt einen eigenen Fehler zu, wer versteckt ihn?",
              "Wird etwas als Pech oder Technik abgetan, obwohl Menschen entschieden haben?",
              "Was geht per Funk nach Nordlicht, was wird zurückgehalten?"]),
 dict(n=21, code="notiz-pinguin", thema="Lügen und Vertuschen", station="Nordlicht", personen=[4, 5, 7],
      fragen=["Wo wird gelogen oder etwas verschwiegen? Was soll damit geschützt werden?",
              "Hilft jemand einem anderen beim Lügen oder Schweigen?",
              "Ändert jemand seine Aussage? Wann und warum?"]),
 dict(n=22, code="spur-orca", thema="Loyalität und Wahrheit", station="Kap Frost", personen=[11, 13, 16, 17],
      fragen=["Wen schützt wer: einen Freund, den eigenen Ruf, die Karriere?",
              "Wann gewinnt die Wahrheit gegen die Loyalität, wann nicht?",
              "Wie wird über Vahl gesprochen, jetzt wo er tot ist?"]),
 dict(n=23, code="fernglas-moos", thema="Wissen und Schweigen", station="Nordlicht", personen=[8, 9, 10],
      fragen=["Wer weiß etwas, das er gar nicht wissen dürfte? Wie geht er damit um?",
              "Wann wird Wissen geteilt, wann zurückgehalten?",
              "Wird jemand ausgegrenzt oder vorschnell beschuldigt?"]),
 dict(n=24, code="zeugen-lot", thema="Wie fair wird ermittelt?", station="Nordlicht", personen=list(range(1, 11)),
      fragen=["Wer leitet die Ermittlung, wer kommt kaum zu Wort?",
              "Werden Verdächtigungen begründet oder nur behauptet?",
              "Wird jemand vorverurteilt, zum Beispiel wegen seines Rufs oder einer Drohung?"]),
 dict(n=25, code="echo-firn", thema="Am Funk", station="Nordlicht", platz="an der Funkstelle zwischen den Gruppen",
      personen=list(range(11, 18)),
      fragen=["Du sitzt an der Funkstelle zwischen den Gruppen. Was wird in den Funkfenstern weitergegeben, was nicht?",
              "Vertrauen die beiden Gruppen einander?",
              "Wer entscheidet, was gesagt wird, und wer bleibt ungehört?"]),
]

INTRO = "Leitstelle Bremerhaven an Station Nordlicht und Außencamp Kap Frost. 15. Juni, 07:30 Uhr Stationszeit. Heute Morgen wurde Dr. Henrik Vahl (54), Leiter des Forschungsprojekts KRYO, tot in der Kühlkammer von Nordlicht gefunden. Die Tür war von außen verriegelt. Der Sturm hält an, Hilfe kommt frühestens in vier Tagen. Bis dahin müsst ihr selbst herausfinden, was passiert ist. Nehmt den Grundriss zu Hilfe: Wer war wann wo? Der Stationsserver ARGUS ist heute Morgen ausgefallen. Sobald er wieder hochfährt, melden wir uns."

RULES = [
 "Du bist deine Figur. Sprich in der Ich-Form.",
 "Du darfst schweigen oder lügen, um dein Geheimnis zu schützen. Zeigt dir jemand einen Beweis, musst du ehrlich reagieren.",
 "Zeig niemandem deinen Bildschirm. Vorlesen und Erzählen ist erlaubt.",
 "Tragt auf dem Grundriss ein, wer wann wo war. Achtet auf die Uhrzeiten!",
 "Nordlicht und Kap Frost sind getrennt. Kontakt gibt es nur in den Funkfenstern: alle 5 Minuten für 1 Minute.",
 "Am Ende schreibst du auf, wer Schuld an Vahls Tod trägt und warum.",
]
