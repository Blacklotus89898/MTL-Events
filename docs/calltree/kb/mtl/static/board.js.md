---
generated_by: calltree
---
# MTL-Events · mtl/static/board.js

## $
MTL-Events · `mtl/static/board.js:12` · javascript
- Called by: `(module)` (mtl/static/board.js:1), `load` (mtl/static/board.js:187), `renderDay` (mtl/static/board.js:112), `renderGrid` (mtl/static/board.js:120), `renderList` (mtl/static/board.js:95), `update` (mtl/static/board.js:167)

## el
MTL-Events · `mtl/static/board.js:13` · javascript
- Called by: `li` (mtl/static/board.js:80), `link` (mtl/static/board.js:19), `renderDay` (mtl/static/board.js:112), `renderGrid` (mtl/static/board.js:120), `renderList` (mtl/static/board.js:95), `seg` (mtl/static/board.js:152)

## link
MTL-Events · `mtl/static/board.js:19` · javascript
- Called by: `li` (mtl/static/board.js:80)
- Calls: `el`

## pad
MTL-Events · `mtl/static/board.js:25` · javascript
- Called by: `iso` (mtl/static/board.js:26)

## iso
MTL-Events · `mtl/static/board.js:26` · javascript
- Called by: `(module)` (mtl/static/board.js:1), `addDay` (mtl/static/board.js:28), `renderGrid` (mtl/static/board.js:120)
- Calls: `pad`

## parse
MTL-Events · `mtl/static/board.js:27` · javascript
- Called by: `addDay` (mtl/static/board.js:28), `monthOf` (mtl/static/board.js:29), `nice` (mtl/static/board.js:30), `renderGrid` (mtl/static/board.js:120)

## addDay
MTL-Events · `mtl/static/board.js:28` · javascript
- Called by: `(module)` (mtl/static/board.js:1), `renderGrid` (mtl/static/board.js:120)
- Calls: `iso`, `parse`

## monthOf
MTL-Events · `mtl/static/board.js:29` · javascript
- Called by: `(module)` (mtl/static/board.js:1), `renderGrid` (mtl/static/board.js:120)
- Calls: `parse`

## nice
MTL-Events · `mtl/static/board.js:30` · javascript
- Called by: `(module)` (mtl/static/board.js:1), `li` (mtl/static/board.js:80), `renderDay` (mtl/static/board.js:112), `renderGrid` (mtl/static/board.js:120)
- Calls: `parse`

## li
MTL-Events · `mtl/static/board.js:80` · javascript
- Called by: `renderDay` (mtl/static/board.js:112), `renderList` (mtl/static/board.js:95)
- Calls: `el`, `link`, `nice`

## renderList
MTL-Events · `mtl/static/board.js:95` · javascript
- Called by: `renderList` (mtl/static/board.js:95), `update` (mtl/static/board.js:167)
- Calls: `$`, `el`, `li`, `renderList`

## renderDay
MTL-Events · `mtl/static/board.js:112` · javascript
- Called by: `renderGrid` (mtl/static/board.js:120), `update` (mtl/static/board.js:167)
- Calls: `$`, `el`, `li`, `nice`

## renderGrid
MTL-Events · `mtl/static/board.js:120` · javascript
- Called by: `(module)` (mtl/static/board.js:1), `renderGrid` (mtl/static/board.js:120), `update` (mtl/static/board.js:167)
- Calls: `$`, `addDay`, `el`, `iso`, `monthOf`, `nice`, `parse`, `renderDay`, `renderGrid`

## seg
MTL-Events · `mtl/static/board.js:152` · javascript
- Called by: `update` (mtl/static/board.js:167)
- Calls: `el`, `update`

## update
MTL-Events · `mtl/static/board.js:167` · javascript
- Called by: `load` (mtl/static/board.js:187), `seg` (mtl/static/board.js:152)
- Calls: `$`, `renderDay`, `renderGrid`, `renderList`, `seg`, `within`

## within
MTL-Events · `mtl/static/board.js:172` · javascript
- Called by: `update` (mtl/static/board.js:167)

## load
MTL-Events · `mtl/static/board.js:187` · javascript
- Called by: `(module)` (mtl/static/board.js:1)
- Calls: `$`, `update`
