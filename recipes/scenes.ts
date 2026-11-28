// The recipes as rig scenes, `recipe:<name>` (recipes/recipes.ts). The rig's scene registry finds this file
// (rig/src/scene.ts); each scene reads the kit index when it's opened.
import type { SceneMaker } from '../rig/src/scene';
import { RECIPES, recipeScene } from './recipes';

let kit: Promise<any> | null = null;
const index = () => (kit ??= fetch('/own/export/kit.json').then((r) => r.json()));
export const scenes: Record<string, SceneMaker> = Object.fromEntries(RECIPES.map((r) => [`recipe:${r.name}`, async () => recipeScene(r, await index())]));
