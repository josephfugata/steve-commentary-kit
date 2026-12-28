// Thumbnail for "Walang CUT" (Day 61). 1920x1080, scaled to 1280x720 on export. Jeo looks off screen; nobody else is shown, so the reveal stays a secret.
import React from 'react';
import {Img, staticFile} from 'remotion';
import {C, FACE, MARKER, Svg} from './d61r/lib';
import {Direk, Rec, Vig} from './d61r/Kit';
import {useFontsReady} from './stickman/kit/theme';
const Z = 1.42, Big: React.FC<{x: number; y: number; size: number; fill: string; children: string}> = ({x, y, size, fill, children}) => <text x={x} y={y} textAnchor="middle" fontFamily={MARKER} fontSize={size} fill={fill} stroke={C.ink} strokeWidth={size * 0.2} strokeLinejoin="round" paintOrder="stroke" transform={`rotate(-4 ${x} ${y})`}>{children}</text>;
export const Thumb61r: React.FC = () => {
  useFontsReady();
  return <div style={{position: 'absolute', inset: 0, overflow: 'hidden', background: C.ink}}>
    <Img src={staticFile('frames/thumb61r.jpg')} style={{position: 'absolute', width: 1920 * Z, height: 1080 * Z, left: 1920 - 1920 * Z, top: -62, filter: 'saturate(1.3) contrast(1.15) brightness(1.22)'}} />
    <Vig k={.5} />
    <Svg>
      <path d="M50,190 V50 H190 M1730,50 H1870 V190 M1870,890 V1030 H1730" fill="none" stroke="#fff" strokeWidth={13} />
      <Rec t={0} x={1500} y={135} s={1.9} />
      <Direk id="th" t={1} f={-1} s={3.5} ground={1560} mega megaR={6} k={[[0, 1560, {lean: 4, aS: 78, aE: 92, bS: -30, bE: 80}]]} faces={[[0, {...FACE.shock, brows: 'angry'} as never, 0]]} />
      <Big x={640} y={870} size={160} fill="#fff">WALANG CUT</Big><Big x={640} y={1045} size={190} fill="#FFD23F">61 DAYS!</Big>
    </Svg>
  </div>;
};
