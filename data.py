"""
Embedded regulatory text and product sheet data.
No external files or APIs — all content from the assessment statement.
"""

REGULATORY_TEXT = """
=== DIRECTIVE MACHINES SIMPLIFIEE (fictif, usage recrutement) ===

Art.4.1 - Securite generale
Le fabricant doit s'assurer que la machine ne presente aucun risque.

Art. 4.2 - Dossier technique
Le dossier technique doit contenir :
a) une description generale de la machine ;
b) les schemas des circuits de commande (electriques, hydrauliques, pneumatiques) ;
c) les notes de calcul justifiant les choix de conception ;
d) la liste des normes harmonisees appliquees ;
e) la declaration CE de conformite.

Art. 5.1 - Marquage CE
Toute machine destinee a etre commercialisee dans l'Union Europeenne doit porter le marquage CE avant mise sur le marche.

Art. 5.2 - Declaration de conformite
La declaration CE doit mentionner : le nom et l'adresse du fabricant, une description de la machine, les directives appliquees, et le cas echeant le numero de l'organisme notifie. Elle doit etre signee par un representant habilite du fabricant.

Art. 6.1 - Protection des elements mobiles
Les elements mobiles presentant un risque doivent etre proteges. Les dispositifs de protection ne doivent pas creer de risques supplementaires et ne doivent pas pouvoir etre neutralises facilement.

Art. 6.2 - Arret d'urgence
Toute machine doit etre equipee d'un ou plusieurs dispositifs d'arret d'urgence permettant d'eviter des situations dangereuses, clairement identifies, rapidement accessibles et conformes a la norme EN 13850.

Art. 7.1 - Notice d'instructions
Toute machine doit etre accompagnee d'une notice d'instructions redigee dans la langue officielle de chaque Etat membre ou la machine est mise sur le marche. La version dans la langue d'origine du fabricant doit egalement etre fournie.

Art. 7.2 - Contenu de la notice
La notice doit contenir : la raison sociale du fabricant, la designation de la machine, les instructions de mise en service, d'utilisation et de maintenance, ainsi que les risques residuels identifies lors de l'evaluation.

Art. 8.1 - Evaluation des risques
Le fabricant doit realiser une evaluation des risques couvrant l'ensemble du cycle de vie de la machine et en consigner les resultats.

Art. 8.2 - Reduction des risques
Ordre de priorite obligatoire : 1) elimination ou reduction des risques par la conception ; 2) mesures de protection ; 3) information des utilisateurs sur les risques residuels.

Art. 9.1 - Organismes notifies
Pour les machines a risque eleve (categorie III ou IV), l'intervention d'un organisme notifie est obligatoire avant mise sur le marche. L'organisme delivre un certificat d'examen CE de type.
"""

PRODUCT_SHEET_TEXT = """
FICHE PRODUIT - TOUR CNC MULTIAXES TX-900

Prenez le temps de tout lire. Certains champs utilisent un vocabulaire different de la norme. D'autres sont presents mais incomplets ou ambigus. C'est delibere.

--- General information ---
Pour les machines a risque eleve (categorie III ou IV), l'intervention d'un organisme notifie est obligatoire avant mise sur le marche. L'organisme delivre un certificat d'examen CE de type.

Fabricant : Precision Industrie SAS
Adresse : 14 rue des Usines, 38000 Grenoble
Signataire : M. Laurent DUBOIS, Directeur Technique
Reference : TX-900-CE-2024
Destination : Usinage de pieces metalliques de haute precision
Marches vises : France, Allemagne, Espagne

DOCUMENTATION
Description generale : PRESENTE (ref DOC-TX900-GEN)
Dossier technique : COMPLET
Notes de calculs mecaniques : PRESENTES
Liste des normes appliquees : EN ISO 23125:2015, EN ISO 13849-1
Schemas electriques : PRESENTS (ref SCH-ELEC-TX900)
Schemas systeme de lubrification : PRESENTS (ref SCH-LUB-TX900)
Declaration CE : SIGNEE par M. Laurent DUBOIS

SECURITE
Capots de protection sur broche et zone d'usinage : OUI, verrouilles
Dispositif de coupure d'urgence : OUI, bouton rouge facade et pupitre
Certification arret urgence : conforme EN ISO 13850
Evaluation des risques : REALISEE - phase d'utilisation (ref EVR-TX900-2024)
Reduction des risques par conception : OUI, documentee

MARQUAGE ET CONFORMITE
Marquage CE appose sur la machine : OUI
Categorie machine : risque standard (non classee categorie III ou IV)
Numero organisme notifie : NON RENSEIGNE
Certificat examen CE de type : NON FOURNI

DOCUMENTATION UTILISATEUR
Notice d'instructions : PRESENTE en francais et en allemand
Contenu notice - mise en service : OUI
Contenu notice - utilisation : OUI
Contenu notice - maintenance : OUI
Contenu notice - risques residuels : OUI (section 8 - Consignes de securite)

NOTE ADMINISTRATIVE
Version notice langue d'origine (anglais) : NON INCLUSE dans la livraison standard
Schemas des circuits de commande CN : EN COURS DE FINALISATION
"""
