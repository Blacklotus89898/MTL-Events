---
generated_by: calltree
---
# MTL-Events · mtl/static/events.js

## el
MTL-Events · `mtl/static/events.js:22` · javascript
- Called by: `item` (mtl/static/events.js:64), `meta` (mtl/static/events.js:55), `renderDay` (mtl/static/events.js:84), `renderGrid` (mtl/static/events.js:97)

## pad
MTL-Events · `mtl/static/events.js:28` · javascript
- Called by: `iso` (mtl/static/events.js:29)

## iso
MTL-Events · `mtl/static/events.js:29` · javascript
- Called by: `(module)` (mtl/static/events.js:1), `index` (mtl/static/events.js:42), `renderGrid` (mtl/static/events.js:97)
- Calls: `pad`

## parse
MTL-Events · `mtl/static/events.js:30` · javascript
- Called by: `(module)` (mtl/static/events.js:1), `daysBetween` (mtl/static/events.js:32), `index` (mtl/static/events.js:42), `nice` (mtl/static/events.js:33), `renderGrid` (mtl/static/events.js:97)

## addDays
MTL-Events · `mtl/static/events.js:31` · javascript
- Called by: `(module)` (mtl/static/events.js:1), `index` (mtl/static/events.js:42), `renderGrid` (mtl/static/events.js:97)

## daysBetween
MTL-Events · `mtl/static/events.js:32` · javascript
- Called by: `index` (mtl/static/events.js:42)
- Calls: `parse`

## nice
MTL-Events · `mtl/static/events.js:33` · javascript
- Called by: `renderDay` (mtl/static/events.js:84), `renderGrid` (mtl/static/events.js:97), `renderOngoing` (mtl/static/events.js:77)
- Calls: `parse`

## index
MTL-Events · `mtl/static/events.js:42` · javascript
- Called by: `load` (mtl/static/events.js:132)
- Calls: `addDays`, `daysBetween`, `iso`, `parse`

## meta
MTL-Events · `mtl/static/events.js:55` · javascript
- Called by: `item` (mtl/static/events.js:64)
- Calls: `el`

## item
MTL-Events · `mtl/static/events.js:64` · javascript
- Called by: `renderDay` (mtl/static/events.js:84), `renderOngoing` (mtl/static/events.js:77)
- Calls: `el`, `meta`

## renderOngoing
MTL-Events · `mtl/static/events.js:77` · javascript
- Called by: `load` (mtl/static/events.js:132)
- Calls: `item`, `nice`

## renderDay
MTL-Events · `mtl/static/events.js:84` · javascript
- Called by: `(module)` (mtl/static/events.js:1), `load` (mtl/static/events.js:132), `renderGrid` (mtl/static/events.js:97)
- Calls: `el`, `item`, `nice`

## inWindow
MTL-Events · `mtl/static/events.js:95` · javascript
- Called by: `renderGrid` (mtl/static/events.js:97)

## renderGrid
MTL-Events · `mtl/static/events.js:97` · javascript
- Called by: `(module)` (mtl/static/events.js:1), `load` (mtl/static/events.js:132), `renderGrid` (mtl/static/events.js:97)
- Calls: `addDays`, `el`, `inWindow`, `iso`, `nice`, `parse`, `renderDay`, `renderGrid`

## load
MTL-Events · `mtl/static/events.js:132` · javascript
- Called by: `(module)` (mtl/static/events.js:1)
- Calls: `index`, `renderDay`, `renderGrid`, `renderOngoing`
