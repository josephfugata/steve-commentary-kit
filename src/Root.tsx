import React from 'react';
import {Composition} from 'remotion';
import {Day61r} from './Day61r';
import plan61r from './d61r/plan.json';
import {Thumb61r} from './Thumb61r';
// new imports go above this line (tools/new_video.py)
const at = {fps: 30, width: 1920, height: 1080}, len = (p: {dur: number}) => Math.round(p.dur * 30);
export const Root: React.FC = () => (
  <>
    <Composition id="Day61r" component={Day61r} durationInFrames={len(plan61r)} {...at} />
    <Composition id="Thumb61r" component={Thumb61r} durationInFrames={60} {...at} />
    {/* new videos go above this line (tools/new_video.py) */}
  </>
);
