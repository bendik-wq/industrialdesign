import React from 'react';
import {CalculateMetadataFunction, Composition, staticFile} from 'remotion';
import {parseMedia} from '@remotion/media-parser';
import {LiquidGlassAd} from './LiquidGlassAd';
import type {AdProps} from './types';
import sample from '../props/test.json';
import {InfoCardReel, InfoCardReelProps} from './InfoCardReel';
import reelSample from '../props/reel_pe.json';
import {ChalkIntro} from './ChalkIntro';
import {GlassCallout, GlassCalloutProps} from './GlassCallout';
import {TopFive, TopFiveProps, top5Duration} from './TopFive';
import {GlassChart} from './GlassChart';
import top5Sample from '../../physio-top5/williamstown.json';

const FPS = 30;

const calculateMetadata: CalculateMetadataFunction<AdProps> = async ({props}) => {
  let seconds = props.durationInSeconds;
  if (!seconds) {
    const media = await parseMedia({
      src: staticFile(props.videoSrc),
      fields: {slowDurationInSeconds: true},
      acknowledgeRemotionLicense: true,
    });
    seconds = media.slowDurationInSeconds;
  }
  return {durationInFrames: Math.max(1, Math.floor(seconds * FPS))};
};

const reelMeta: CalculateMetadataFunction<InfoCardReelProps> = async ({props}) => ({
  durationInFrames: Math.max(1, Math.floor((props.durationInSeconds ?? 10) * FPS)),
});

export const RemotionRoot: React.FC = () => (
  <>
  <Composition id="GlassCallout" component={GlassCallout} width={1920} height={1080} fps={24000 / 1001} durationInFrames={120}
    defaultProps={{videoSrc: 'longform_clean.mp4', startFrame: 0, durationInFrames: 120, variant: 'drop', h: 'Most people are too *smart* for business.', at: [6]} as GlassCalloutProps}
    calculateMetadata={async ({props}) => ({durationInFrames: (props as GlassCalloutProps).durationInFrames})} />
  <Composition id="GlassChart" component={GlassChart} width={1600} height={2000} fps={30} durationInFrames={1} defaultProps={{chart: 'buy' as const}} />
  <Composition id="TopFive" component={TopFive} width={1080} height={1920} fps={FPS} durationInFrames={top5Duration()}
    defaultProps={top5Sample as TopFiveProps} calculateMetadata={async ({props}) => ({durationInFrames: top5Duration(props as TopFiveProps)})} />
  <Composition id="TopFiveWide" component={TopFive} width={1920} height={1080} fps={FPS} durationInFrames={top5Duration()}
    defaultProps={top5Sample as TopFiveProps} calculateMetadata={async ({props}) => ({durationInFrames: top5Duration(props as TopFiveProps)})} />
  <Composition id="ChalkIntro" component={ChalkIntro} width={1920} height={1080} fps={FPS} durationInFrames={960} />
  <Composition
    id="InfoCardReel"
    component={InfoCardReel}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS * 10}
    defaultProps={reelSample as InfoCardReelProps}
    calculateMetadata={reelMeta}
  />
  <Composition
    id="LiquidGlassAd"
    component={LiquidGlassAd}
    width={1080}
    height={1920}
    fps={FPS}
    durationInFrames={FPS * 10}
    defaultProps={sample as AdProps}
    calculateMetadata={calculateMetadata}
  />
  </>
);
