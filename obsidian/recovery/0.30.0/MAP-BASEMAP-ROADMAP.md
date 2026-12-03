# Fond cartographique — décision de conception (Alpha 17)

## Diagnostic à vérifier sur la version installée

Les sources TypeScript récupérées dans `obsidian/src/MapTiles.ts` utilisent Leaflet,
un cache OpenFreeMap/OpenMapTiles et le relief Natural Earth. Le relief est plafonné
à z6 natif ; la couche vectorielle est plafonnée à z12 et dessine landcover,
landuse, water, waterway et building, mais pas les couches de noms géographiques.
L'agrandissement au-delà du niveau natif n'ajoute pas de relief réel.
Le bundle 0.22.9 récupéré est la référence de livraison : vérifier ces paramètres
dans le bundle avant tout changement de fournisseur.

## Cible

- Un fond physique neutre, relief ombré léger, hydrographie détaillée, côtes nettes.
- Les lieux bibliques restent prioritaires sur toute toponymie contemporaine.
- Les routes, bâtiments et frontières actuels ne doivent pas être interprétés comme anciens.
- Un fond de référence contemporain optionnel pour situer les lieux.
- Thèmes clair et sombre conçus comme deux palettes, sans inversion globale de la carte.
- Même interface de couches et mêmes filtres de période qu'aujourd'hui.

## Sources candidates

- OpenFreeMap : données OSM vectorielles existantes ; service public annoncé gratuit
  et sans clé. https://openfreemap.org/
- Mapterhorn : modèle d'altitude mondial et régional, tuiles Terrarium ;
  examiner couverture, attribution par source, coût réseau et conditions de cache.
  https://mapterhorn.com/attribution
- Terrain Tiles (AWS Open Data) : alternative pour données d'altitude Terrarium.
  https://registry.opendata.aws/terrain-tiles/
- MapLibre sait combiner tuiles vectorielles et raster-dem :
  https://maplibre.org/maplibre-style-spec/sources/

## Expérimentation suivante

Comparer les trois régions de référence : vallée du Jourdain, Galilée,
Jérusalem et environs. Tester les mêmes niveaux de zoom (6, 9, 12, 14),
la lisibilité des cours d'eau, les contours des reliefs et les noms.
Prioriser un rendu 2D et vérifier les performances sur Android.

Conserver le cache Leaflet et les cartes hors connexion tant que la nouvelle
solution n'a pas passé les tests. Un changement de moteur vers MapLibre n'est
pas encore décidé. Ne pas modifier le modèle de données historiques, les
coordonnées des sites ni les tracés documentés pour améliorer leur apparence.
Les paysages, les lits de rivières, les rivages et les noms modernes ne sont
pas une reconstruction de l'Antiquité. Maintenir les attributions et les
distinctions entre positions attestées, estimées et tracés schématiques.

Aucune nouvelle source cartographique n'est activée par l'Alpha 17.


## Alpha 19 — expérimentation Mapterhorn

Le relief physique conserve Natural Earth sous une couche d'ombrage issue
de tuiles d'altitude Terrarium WebP de 512 px (Mapterhorn, z7 à z12 natifs).
Le modèle global est annoncé à 30 m ; la résolution effectivement visible
dépend de la couverture, de l'échelle et des tuiles disponibles. L'ombrage
est calculé par différences finies en tenant compte de la latitude.
Le fond de repérage contemporain ne charge pas cette couche.

Les images brutes consultées sont stockées dans `Cartes/tiles/mapterhorn-dem-1`,
en utilisant le limiteur de requêtes et le cache existants. En mode hors ligne,
aucune requête terrain n'est initiée. Les tuiles parentes en cache sont
utilisées si disponibles, sinon la couche transparente laisse apparaître
Natural Earth. Le vidage du cache inclut les WebP. Les téléchargements
régionaux existants ne sont pas étendus aux DEM pour l'instant : Mapterhorn
recommande les extraits PMTiles pour les téléchargements en masse.
L'attribution reste visible, avec lien vers les sources d'altitude.

Documentation : https://mapterhorn.com/data-access/ et https://mapterhorn.com/faq/.
Les tests automatisés couvrent le décodage et l'ombrage sur une tuile
synthétique, pas la couverture réelle ni les performances Android.
Vérifier sur Obsidian les raccords de tuiles, la vallée du Jourdain,
la Galilée, la Judée et les modes clair/sombre avant une RC.
