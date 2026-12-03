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
