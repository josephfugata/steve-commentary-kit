// "Walang sumisigaw ng CUT", the finished example. Timeline: d61r/timeline.py. Drawings: d61r/Scenes.tsx. Sounds: d61r/sfx.py.
import {episode} from './Episode';
import * as lib from './d61r/lib';
import {SH} from './d61r/Scenes';
import plan from './d61r/plan.json';
export const Day61r = episode(lib, SH, plan.dur, {black: 'black', capY: (t) => (t > lib.M.dad && t < lib.M.dad_e ? 925 : 1040)});
