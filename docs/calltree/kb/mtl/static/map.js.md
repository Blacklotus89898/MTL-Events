---
generated_by: calltree
---
# MTL-Events · mtl/static/map.js

## getJSON
MTL-Events · `mtl/static/map.js:37` · javascript
- Called by: `loadBixi` (mtl/static/map.js:351), `loadBuses` (mtl/static/map.js:325), `loadMetro` (mtl/static/map.js:293), `loadShapes` (mtl/static/map.js:306)

## el
MTL-Events · `mtl/static/map.js:40` · javascript
- Called by: `buildList` (mtl/static/map.js:131), `lineSwatch` (mtl/static/map.js:163), `pointSwatch` (mtl/static/map.js:168), `renderHeader` (mtl/static/map.js:272), `renderLegend` (mtl/static/map.js:173), `row` (mtl/static/map.js:156)

## routeLabel
MTL-Events · `mtl/static/map.js:46` · javascript
- Called by: `buildList` (mtl/static/map.js:131), `busLineData` (mtl/static/map.js:261), `renderLegend` (mtl/static/map.js:173)

## pickColor
MTL-Events · `mtl/static/map.js:51` · javascript
- Called by: `addRoute` (mtl/static/map.js:57)

## addRoute
MTL-Events · `mtl/static/map.js:57` · javascript
- Called by: `(module)` (mtl/static/map.js:1), `buildList` (mtl/static/map.js:131), `setupLayers` (mtl/static/map.js:391)
- Calls: `pickColor`

## removeRoute
MTL-Events · `mtl/static/map.js:63` · javascript
- Called by: `buildList` (mtl/static/map.js:131), `renderLegend` (mtl/static/map.js:173)

## syncUrl
MTL-Events · `mtl/static/map.js:69` · javascript
- Called by: `selectionChanged` (mtl/static/map.js:76), `setBixi` (mtl/static/map.js:366)

## selectionChanged
MTL-Events · `mtl/static/map.js:76` · javascript
- Called by: `(module)` (mtl/static/map.js:1), `buildList` (mtl/static/map.js:131), `renderLegend` (mtl/static/map.js:173), `setupLayers` (mtl/static/map.js:391)
- Calls: `busLineData`, `loadBuses`, `renderLegend`, `setSrc`, `syncUrl`

## setPicker
MTL-Events · `mtl/static/map.js:100` · javascript
- Called by: `(module)` (mtl/static/map.js:1)

## filterList
MTL-Events · `mtl/static/map.js:117` · javascript
- Called by: `buildList` (mtl/static/map.js:131)

## sortRoutes
MTL-Events · `mtl/static/map.js:125` · javascript

## buildList
MTL-Events · `mtl/static/map.js:131` · javascript
- Called by: `loadShapes` (mtl/static/map.js:306)
- Calls: `addRoute`, `el`, `filterList`, `removeRoute`, `routeLabel`, `selectionChanged`

## row
MTL-Events · `mtl/static/map.js:156` · javascript
- Called by: `renderLegend` (mtl/static/map.js:173)
- Calls: `el`

## lineSwatch
MTL-Events · `mtl/static/map.js:163` · javascript
- Called by: `renderLegend` (mtl/static/map.js:173)
- Calls: `el`

## pointSwatch
MTL-Events · `mtl/static/map.js:168` · javascript
- Called by: `renderLegend` (mtl/static/map.js:173)
- Calls: `el`

## renderLegend
MTL-Events · `mtl/static/map.js:173` · javascript
- Called by: `(module)` (mtl/static/map.js:1), `refreshStatic` (mtl/static/map.js:286), `renderLegend` (mtl/static/map.js:173), `selectionChanged` (mtl/static/map.js:76)
- Calls: `el`, `lineSwatch`, `pointSwatch`, `removeRoute`, `renderLegend`, `routeLabel`, `row`, `selectionChanged`, `setBixi`

## metroColor
MTL-Events · `mtl/static/map.js:242` · javascript
- Called by: `metroData` (mtl/static/map.js:245)

## metroData
MTL-Events · `mtl/static/map.js:245` · javascript
- Called by: `refreshStatic` (mtl/static/map.js:286)
- Calls: `metroColor`

## busLineData
MTL-Events · `mtl/static/map.js:261` · javascript
- Called by: `refreshStatic` (mtl/static/map.js:286), `selectionChanged` (mtl/static/map.js:76)
- Calls: `routeLabel`

## renderHeader
MTL-Events · `mtl/static/map.js:272` · javascript
- Called by: `(module)` (mtl/static/map.js:1), `refreshStatic` (mtl/static/map.js:286)
- Calls: `el`

## setSrc
MTL-Events · `mtl/static/map.js:282` · javascript
- Called by: `loadBixi` (mtl/static/map.js:351), `loadBuses` (mtl/static/map.js:325), `refreshStatic` (mtl/static/map.js:286), `selectionChanged` (mtl/static/map.js:76), `setBixi` (mtl/static/map.js:366)

## refreshStatic
MTL-Events · `mtl/static/map.js:286` · javascript
- Called by: `loadMetro` (mtl/static/map.js:293), `loadShapes` (mtl/static/map.js:306)
- Calls: `busLineData`, `metroData`, `renderHeader`, `renderLegend`, `setSrc`

## loadMetro
MTL-Events · `mtl/static/map.js:293` · javascript
- Called by: `(module)` (mtl/static/map.js:1)
- Calls: `getJSON`, `refreshStatic`

## retryShapes
MTL-Events · `mtl/static/map.js:303` · javascript
- Called by: `loadShapes` (mtl/static/map.js:306)
- Calls: `loadShapes`

## loadShapes
MTL-Events · `mtl/static/map.js:306` · javascript
- Called by: `(module)` (mtl/static/map.js:1), `retryShapes` (mtl/static/map.js:303)
- Calls: `buildList`, `getJSON`, `refreshStatic`, `retryShapes`

## loadBuses
MTL-Events · `mtl/static/map.js:325` · javascript
- Called by: `(module)` (mtl/static/map.js:1), `selectionChanged` (mtl/static/map.js:76)
- Calls: `getJSON`, `setSrc`, `tick`

## bixiColor
MTL-Events · `mtl/static/map.js:347` · javascript
- Called by: `loadBixi` (mtl/static/map.js:351)

## loadBixi
MTL-Events · `mtl/static/map.js:351` · javascript
- Called by: `(module)` (mtl/static/map.js:1), `setBixi` (mtl/static/map.js:366)
- Calls: `bixiColor`, `getJSON`, `setSrc`

## setBixi
MTL-Events · `mtl/static/map.js:366` · javascript
- Called by: `renderLegend` (mtl/static/map.js:173)
- Calls: `loadBixi`, `setSrc`, `syncUrl`

## tick
MTL-Events · `mtl/static/map.js:373` · javascript
- Called by: `loadBuses` (mtl/static/map.js:325)

## showPopup
MTL-Events · `mtl/static/map.js:378` · javascript
- Called by: `wire` (mtl/static/map.js:381)

## wire
MTL-Events · `mtl/static/map.js:381` · javascript
- Called by: `setupLayers` (mtl/static/map.js:391)
- Calls: `showPopup`

## plural
MTL-Events · `mtl/static/map.js:389` · javascript
- Called by: `setupLayers` (mtl/static/map.js:391)

## setupLayers
MTL-Events · `mtl/static/map.js:391` · javascript
- Called by: `(module)` (mtl/static/map.js:1)
- Calls: `addRoute`, `plural`, `selectionChanged`, `wire`
