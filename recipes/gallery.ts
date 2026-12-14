// The recipes the public piece gallery lists, in the order its Recipes tab shows them. Every other recipe in
// recipes.ts is an internal demo: a rig scene (`recipe:<name>`) for make preview and make look, checked by
// recipes/check.ts, but never rendered by CI or published to the media store's index (rig/render/plan.ts and
// publish.ts read this list), so the gallery never sees it.
//
// A recipe goes here only after someone has looked at it from every side and judged it as finished as the ones
// already here (recipes/README.md, "Promoting a recipe to the gallery"). Taking one out drops it from the next
// published index, and the gallery's own publish then removes its page.
export const GALLERY: readonly string[] = [
  'smithy', 'crossroads', 'campsite', 'river-gorge', 'tavern', 'cob-cottage', 'market-hall', 'mine', 'windmill',
  'lumbermill', 'hill-brook', 'chapel', 'smallholding', 'harbour-quay', 'valley-falls', 'timber-house', 'village-green',
];
