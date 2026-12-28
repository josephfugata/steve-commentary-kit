// Steve is black ink made for white paper. Over footage he needs a sticker edge: a white outline grown from his own shape.
import React from 'react';
export const Sticker: React.FC<{children: React.ReactNode; edge?: number; id: string}> = ({children, edge = 9, id}) => (
  <>
    <filter id={id} x="-20%" y="-20%" width="140%" height="140%">
      <feMorphology in="SourceAlpha" operator="dilate" radius={edge} result="fat" />
      <feGaussianBlur in="fat" stdDeviation="1.2" result="soft" />
      <feComponentTransfer in="soft" result="solid"><feFuncA type="linear" slope="4" intercept="-1.4" /></feComponentTransfer>
      <feFlood floodColor="#FCFBF8" /><feComposite in2="solid" operator="in" result="edge" />
      <feDropShadow in="edge" dx="0" dy="7" stdDeviation="7" floodColor="#000" floodOpacity="0.45" result="lifted" />
      <feMerge><feMergeNode in="lifted" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>
    <g filter={`url(#${id})`}>{children}</g>
  </>
);
