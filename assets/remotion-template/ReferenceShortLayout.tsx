import React from 'react';
import {
  AbsoluteFill,
  Easing,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import waveform from './waveform-data.json';
import {captions, guides, type CaptionItem, type GuideItem} from './timeline';

const SOURCE = staticFile('__SOURCE_STATIC_PATH__');
const GREEN = '#38E889';
const CYAN = '#27CCF3';
const OFF_WHITE = '#F5F6F8';
const INK = '#080A10';

export type ReferenceEffectOptions = {
  glitchFrames?: number[];
  shotCuts?: Array<{frame: number; scale: number}>;
};

export type KaraokeWord = {
  text: string;
  start: number;
  end: number;
};

export type KaraokeCue = {
  start: number;
  end: number;
  words: KaraokeWord[];
  lineBreakAfter?: number;
};

export type OpeningThumbnail = {
  eyebrow: string;
  title: string;
  accent: string;
  subtitle: string;
};

const getEffectLocalFrame = (frame: number, starts: number[] | undefined, duration: number) => {
  if (!starts) return null;
  const start = starts.find((candidate) => frame >= candidate && frame < candidate + duration);
  return start === undefined ? null : frame - start;
};

const getGlitchStyle = (localFrame: number | null): React.CSSProperties => {
  if (localFrame === null) return {};
  const offsets = [-4, 3, -2, 1];
  const offset = offsets[Math.min(offsets.length - 1, localFrame)];
  const strength = Math.max(0, 1 - localFrame / 4);
  return {
    transform: `translateX(${offset}px)`,
    filter: `drop-shadow(${-4 * strength}px 0 rgba(255,34,103,.88)) drop-shadow(${4 * strength}px 0 rgba(33,225,255,.88))`,
  };
};

const renderAccent = (text: string, accent: string) => {
  if (!text.includes(accent)) return text;
  const [before, after] = text.split(accent);
  return <>{before}<span style={{color: GREEN}}>{accent}</span>{after}</>;
};

const BlurredVideoBackground: React.FC = () => (
  <AbsoluteFill style={{overflow: 'hidden', backgroundColor: INK}}>
    <OffthreadVideo
      src={SOURCE}
      muted
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: 'scale(1.35)',
        filter: 'blur(54px) brightness(.31) saturate(.78)',
      }}
    />
    <AbsoluteFill
      style={{
        background:
          'radial-gradient(circle at 72% 23%, rgba(39,204,243,.27), transparent 28%), radial-gradient(circle at 26% 72%, rgba(126,48,54,.32), transparent 34%), linear-gradient(180deg, rgba(8,10,16,.35), rgba(8,10,16,.12) 43%, rgba(8,10,16,.68) 100%)',
      }}
    />
    <AbsoluteFill style={{boxShadow: 'inset 0 0 160px 54px rgba(0,0,0,.72)'}} />
  </AbsoluteFill>
);

const TopicStrap: React.FC<{effects?: ReferenceEffectOptions}> = ({effects}) => {
  const frame = useCurrentFrame();
  const pulse = interpolate(Math.sin((frame / 30) * Math.PI * 2), [-1, 1], [.86, 1.1]);
  const glitchFrame = getEffectLocalFrame(frame, effects?.glitchFrames, 4);
  return (
    <div
      style={{
        position: 'absolute',
        left: 48,
        top: 108,
        width: 984,
        height: 104,
        borderRadius: 12,
        background: 'rgba(8,10,16,.90)',
        display: 'flex',
        alignItems: 'center',
        padding: '0 28px',
        boxShadow: '0 12px 40px rgba(0,0,0,.36)',
        color: OFF_WHITE,
        fontFamily: 'Pretendard, sans-serif',
        fontSize: 37,
        fontWeight: 900,
        letterSpacing: -1.5,
        ...getGlitchStyle(glitchFrame),
      }}
    >
      <span
        style={{
          width: 14,
          height: 14,
          borderRadius: 99,
          backgroundColor: GREEN,
          boxShadow: `0 0 16px ${GREEN}`,
          marginRight: 18,
          transform: `scale(${pulse})`,
          flex: '0 0 auto',
        }}
      />
      GPT와 대화하면 고객의 숨은 욕구가 보인다
    </div>
  );
};

const GuideText: React.FC<{item: GuideItem; opacity: number; translateY: number}> = ({item, opacity, translateY}) => {
  const titleLength = item.title.replaceAll(' ', '').length;
  const titleSize = titleLength > 15 ? 39 : titleLength > 12 ? 43 : 48;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '18px 34px 22px',
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      <div
        style={{
          color: OFF_WHITE,
          fontFamily: 'Pretendard, sans-serif',
          fontSize: titleSize,
          fontWeight: 900,
          lineHeight: 1.08,
          letterSpacing: -2.1,
          whiteSpace: 'nowrap',
          textAlign: 'center',
        }}
      >
        {item.title}
      </div>
      <div
        style={{
          color: 'rgba(245,246,248,.82)',
          fontFamily: 'Pretendard, sans-serif',
          fontSize: 29,
          fontWeight: 700,
          lineHeight: 1.18,
          letterSpacing: -1.2,
          whiteSpace: 'nowrap',
          marginTop: 18,
          textAlign: 'center',
        }}
      >
        {item.description}
      </div>
    </div>
  );
};

export type OpeningTitle = {
  title: string;
  description: string;
  durationInFrames: number;
};

const DynamicGuideCard: React.FC<{openingTitle?: OpeningTitle; effects?: ReferenceEffectOptions}> = ({openingTitle, effects}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const second = frame / fps;
  const showingOpeningTitle = Boolean(openingTitle) && frame < (openingTitle?.durationInFrames ?? 0);
  const currentIndex = Math.max(0, guides.findIndex((item) => second >= item.start && second < item.end));
  const current = showingOpeningTitle && openingTitle
    ? {start: 0, end: openingTitle.durationInFrames / fps, title: openingTitle.title, description: openingTitle.description}
    : guides[currentIndex] ?? guides[guides.length - 1];
  const localFrame = frame - Math.round(current.start * fps);
  const returningFromOpeningTitle = Boolean(openingTitle)
    && !showingOpeningTitle
    && frame < (openingTitle?.durationInFrames ?? 0) + 5;
  const transition = showingOpeningTitle || (currentIndex === 0 && !returningFromOpeningTitle)
    ? 1
    : interpolate(
      returningFromOpeningTitle ? frame - (openingTitle?.durationInFrames ?? 0) : localFrame,
      [0, 5],
      [.12, 1],
      {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)},
    );
  const glitchFrame = getEffectLocalFrame(frame, effects?.glitchFrames, 4);
  const glitchStrength = glitchFrame === null ? 0 : Math.max(0, 1 - glitchFrame / 4);

  return (
    <div
      style={{
        position: 'absolute',
        left: 214,
        top: 240,
        width: 652,
        height: 198,
        borderRadius: 24,
        background: 'rgba(8,10,16,.90)',
        border: `2px solid ${CYAN}`,
        boxShadow: '0 0 34px rgba(39,204,243,.38), 0 18px 60px rgba(0,0,0,.38)',
        overflow: 'hidden',
        ...getGlitchStyle(glitchFrame),
      }}
    >
      <GuideText item={current} opacity={transition} translateY={8 * (1 - transition)} />
      {glitchFrame !== null ? (
        <>
          <div
            style={{
              position: 'absolute',
              left: -10,
              right: -10,
              top: 55 + glitchFrame * 8,
              height: 7,
              background: `linear-gradient(90deg, rgba(255,35,105,${.7 * glitchStrength}), rgba(255,255,255,${.32 * glitchStrength}) 48%, rgba(25,222,255,${.7 * glitchStrength}))`,
              transform: `translateX(${glitchFrame % 2 === 0 ? 14 : -12}px)`,
              mixBlendMode: 'screen',
            }}
          />
          <div
            style={{
              position: 'absolute',
              left: -10,
              right: -10,
              top: 126 - glitchFrame * 6,
              height: 4,
              background: `linear-gradient(90deg, rgba(25,222,255,${.65 * glitchStrength}), transparent 44%, rgba(255,35,105,${.65 * glitchStrength}))`,
              transform: `translateX(${glitchFrame % 2 === 0 ? -9 : 11}px)`,
              mixBlendMode: 'screen',
            }}
          />
        </>
      ) : null}
    </div>
  );
};

const CenterLongformWindow: React.FC<{effects?: ReferenceEffectOptions}> = ({effects}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const second = frame / fps;
  const guideIndex = Math.max(0, guides.findIndex((item) => second >= item.start && second < item.end));
  const guide = guides[guideIndex] ?? guides[guides.length - 1];
  const localFrame = frame - Math.round(guide.start * fps);
  const activeCut = effects?.shotCuts
    ? [...effects.shotCuts].reverse().find((cut) => frame >= cut.frame)
    : undefined;
  const punch = activeCut?.scale ?? interpolate(localFrame, [0, 10, 34], [1.018, 1.0, 1.008], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.out(Easing.cubic),
    });
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: 560,
        width: 1080,
        height: 608,
        overflow: 'hidden',
        borderRadius: 14,
        boxShadow: '0 20px 70px rgba(0,0,0,.5)',
        backgroundColor: '#FFFFFF',
      }}
    >
      <OffthreadVideo
        src={SOURCE}
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${punch})`,
        }}
      />
    </div>
  );
};

const CaptionText: React.FC<{item: CaptionItem; opacity: number; translateY: number}> = ({item, opacity, translateY}) => {
  const compactLength = item.text.replaceAll(' ', '').length;
  const fontSize = compactLength > 16 ? 54 : compactLength > 13 ? 60 : compactLength > 10 ? 68 : 76;
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        color: OFF_WHITE,
        fontFamily: 'Pretendard, sans-serif',
        fontSize,
        fontWeight: 900,
        lineHeight: 1.08,
        letterSpacing: -3,
        whiteSpace: 'nowrap',
        textAlign: 'center',
        WebkitTextStroke: '3px rgba(0,0,0,.72)',
        paintOrder: 'stroke fill',
        textShadow: '0 6px 18px rgba(0,0,0,.84)',
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      {renderAccent(item.text, item.accent)}
    </div>
  );
};

const PhraseSubtitle: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const second = frame / fps;
  const currentIndex = Math.max(0, captions.findIndex((item) => second >= item.start && second < item.end));
  const current = captions[currentIndex] ?? captions[captions.length - 1];
  const localFrame = frame - Math.round(current.start * fps);
  const transition = currentIndex === 0
    ? 1
    : interpolate(localFrame, [0, 3], [.12, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <div style={{position: 'absolute', left: 120, top: 1300, width: 810, height: 120}}>
      <CaptionText item={current} opacity={transition} translateY={5 * (1 - transition)} />
    </div>
  );
};

const KaraokeWords: React.FC<{
  cue: KaraokeCue;
  second: number;
  opening?: boolean;
}> = ({cue, second, opening = false}) => {
  const compactLength = cue.words.reduce((sum, word) => sum + word.text.replaceAll(' ', '').length, 0);
  const fontSize = opening
    ? 72
    : compactLength > 26
      ? 46
      : compactLength > 20
        ? 51
        : compactLength > 15
          ? 57
          : 66;
  const renderLine = (words: KaraokeWord[], lineOffset: number) => (
    <div style={{whiteSpace: 'nowrap'}}>
      {words.map((word, index) => {
        const absoluteIndex = lineOffset + index;
        const firstWordBeforeSpeech = absoluteIndex === 0 && second >= cue.start && second < word.start;
        const active = firstWordBeforeSpeech || (second >= word.start && second < word.end);
        const completed = second >= word.end;
        const color = active || completed ? GREEN : OFF_WHITE;
        return (
          <React.Fragment key={`${word.start}-${word.text}`}>
            {index > 0 ? ' ' : null}
            <span
              style={{
                color,
                textShadow: active
                  ? `0 0 24px rgba(56,232,137,.68), 0 6px 18px rgba(0,0,0,.88)`
                  : completed
                    ? `0 0 14px rgba(56,232,137,.34), 0 6px 18px rgba(0,0,0,.88)`
                    : '0 6px 18px rgba(0,0,0,.88)',
                transform: active ? 'scale(1.045)' : 'scale(1)',
                display: 'inline-block',
              }}
            >
              {word.text}
            </span>
          </React.Fragment>
        );
      })}
    </div>
  );
  const breakAfter = opening ? cue.lineBreakAfter : undefined;
  const firstLine = breakAfter ? cue.words.slice(0, breakAfter) : cue.words;
  const secondLine = breakAfter ? cue.words.slice(breakAfter) : [];
  return (
    <div
      style={{
        color: OFF_WHITE,
        fontFamily: 'Pretendard, sans-serif',
        fontSize,
        fontWeight: 900,
        lineHeight: opening ? 1.28 : 1.1,
        letterSpacing: opening ? -2.8 : -3,
        textAlign: 'center',
        WebkitTextStroke: opening ? '2px rgba(0,0,0,.62)' : '3px rgba(0,0,0,.72)',
        paintOrder: 'stroke fill',
      }}
    >
      {renderLine(firstLine, 0)}
      {secondLine.length > 0 ? renderLine(secondLine, breakAfter ?? 0) : null}
    </div>
  );
};

const KaraokeSubtitle: React.FC<{
  cues: KaraokeCue[];
  hideUntilFrame?: number;
}> = ({cues, hideUntilFrame = 0}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (frame < hideUntilFrame) return null;
  const second = frame / fps;
  const matchingIndex = cues.findIndex((cue) => second >= cue.start && second < cue.end);
  const previousIndex = cues.reduce((result, cue, index) => second >= cue.start ? index : result, 0);
  const currentIndex = matchingIndex >= 0 ? matchingIndex : previousIndex;
  const current = cues[currentIndex] ?? cues[cues.length - 1];
  const localFrame = frame - Math.round(current.start * fps);
  const transition = currentIndex === 0
    ? 1
    : interpolate(localFrame, [0, 3], [.18, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.out(Easing.cubic),
    });
  return (
    <div
      style={{
        position: 'absolute',
        left: 70,
        top: 1278,
        width: 940,
        height: 165,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        opacity: transition,
        transform: `translateY(${5 * (1 - transition)}px)`,
      }}
    >
      <KaraokeWords cue={current} second={second} />
    </div>
  );
};

const OpeningKaraokeOverlay: React.FC<{
  cues: KaraokeCue[];
  durationInFrames: number;
}> = ({cues, durationInFrames}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (frame >= durationInFrames) return null;
  const cue = cues[0];
  const opacity = interpolate(frame, [durationInFrames - 6, durationInFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  return (
    <AbsoluteFill style={{opacity, pointerEvents: 'none'}}>
      <AbsoluteFill
        style={{
          background: 'linear-gradient(180deg, rgba(2,4,10,.72), rgba(2,4,10,.82) 34%, rgba(2,4,10,.88) 68%, rgba(2,4,10,.76))',
          boxShadow: 'inset 0 0 180px 56px rgba(0,0,0,.62)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 70,
          top: 720,
          width: 940,
          height: 330,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <KaraokeWords cue={cue} second={frame / fps} opening />
        <div
          style={{
            width: 300,
            height: 10,
            borderRadius: 99,
            marginTop: 42,
            background: `linear-gradient(90deg, ${GREEN} 0%, ${OFF_WHITE} 50%, ${GREEN} 100%)`,
            boxShadow: '0 0 18px rgba(56,232,137,.46)',
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

const OpeningThumbnailOverlay: React.FC<{
  thumbnail: OpeningThumbnail;
  durationInFrames: number;
}> = ({thumbnail, durationInFrames}) => {
  const frame = useCurrentFrame();
  if (frame >= durationInFrames) return null;
  const opacity = interpolate(frame, [durationInFrames - 6, durationInFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });
  const titleParts = thumbnail.title.split(thumbnail.accent);
  return (
    <AbsoluteFill style={{opacity, pointerEvents: 'none'}}>
      <AbsoluteFill
        style={{
          background: 'linear-gradient(180deg, rgba(2,4,10,.74), rgba(2,4,10,.84) 34%, rgba(2,4,10,.91) 68%, rgba(2,4,10,.78))',
          boxShadow: 'inset 0 0 190px 62px rgba(0,0,0,.68)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 70,
          top: 660,
          width: 940,
          height: 440,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          fontFamily: 'Pretendard, sans-serif',
        }}
      >
        <div
          style={{
            color: GREEN,
            fontSize: 30,
            fontWeight: 800,
            letterSpacing: 1.8,
            marginBottom: 24,
          }}
        >
          {thumbnail.eyebrow}
        </div>
        <div
          style={{
            color: OFF_WHITE,
            fontSize: 78,
            fontWeight: 950,
            lineHeight: 1.14,
            letterSpacing: -4.2,
            WebkitTextStroke: '2px rgba(0,0,0,.68)',
            paintOrder: 'stroke fill',
            textShadow: '0 8px 24px rgba(0,0,0,.9)',
          }}
        >
          {titleParts.length === 2 ? (
            <>{titleParts[0]}<br /><span style={{color: GREEN, textShadow: '0 0 24px rgba(56,232,137,.48), 0 8px 24px rgba(0,0,0,.9)'}}>{thumbnail.accent}</span>{titleParts[1]}</>
          ) : thumbnail.title}
        </div>
        <div
          style={{
            width: 330,
            height: 8,
            borderRadius: 99,
            marginTop: 34,
            background: `linear-gradient(90deg, ${GREEN} 0%, ${OFF_WHITE} 50%, ${GREEN} 100%)`,
            boxShadow: '0 0 18px rgba(56,232,137,.42)',
          }}
        />
        <div
          style={{
            color: 'rgba(245,246,248,.88)',
            fontSize: 34,
            fontWeight: 700,
            letterSpacing: -1.4,
            marginTop: 28,
            textShadow: '0 5px 16px rgba(0,0,0,.9)',
          }}
        >
          {thumbnail.subtitle}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const AudioReactiveWaveform: React.FC = () => {
  const frame = useCurrentFrame();
  const amplitude = waveform.amplitudes[Math.min(waveform.amplitudes.length - 1, frame)] ?? 0;
  const bars = 48;
  return (
    <div
      style={{
        position: 'absolute',
        left: 135,
        top: 1580,
        width: 810,
        height: 165,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}
    >
      {Array.from({length: bars}).map((_, index) => {
        const distance = Math.abs(index - (bars - 1) / 2) / ((bars - 1) / 2);
        const centerWeight = 1 - distance;
        const pairIndex = Math.floor(Math.abs(index - (bars - 1) / 2));
        const variation = .86 + .14 * Math.sin(frame * .24 + pairIndex * .78);
        const height = 14 + amplitude * (42 + 103 * Math.pow(centerWeight, 1.35)) * variation;
        const hue = 158 + centerWeight * 30;
        const color = `hsl(${hue} 82% 57%)`;
        return (
          <div
            key={index}
            style={{
              width: 10,
              height,
              borderRadius: 99,
              backgroundColor: color,
              boxShadow: `0 0 18px ${color}`,
              opacity: .95,
            }}
          />
        );
      })}
    </div>
  );
};

const BrandMark: React.FC = () => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      right: 0,
      top: 1832,
      textAlign: 'center',
      color: 'rgba(255,255,255,.48)',
      fontFamily: 'Pretendard, sans-serif',
      fontSize: 24,
      fontWeight: 700,
      letterSpacing: 12,
    }}
  >
    AI 커머스 브레인
  </div>
);

const ProgressLine: React.FC = () => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  return (
    <div
      style={{
        position: 'absolute',
        top: 0,
        left: 0,
        height: 4,
        width: `${Math.min(1, frame / (durationInFrames - 1)) * 100}%`,
        background: `linear-gradient(90deg, ${GREEN}, ${CYAN})`,
        boxShadow: `0 0 12px ${CYAN}`,
      }}
    />
  );
};

export const ReferenceShortLayout: React.FC<{
  openingTitle?: OpeningTitle;
  effects?: ReferenceEffectOptions;
  karaokeCues?: KaraokeCue[];
  openingKaraokeDurationInFrames?: number;
  openingThumbnail?: OpeningThumbnail;
}> = ({openingTitle, effects, karaokeCues, openingKaraokeDurationInFrames = 0, openingThumbnail}) => (
  <AbsoluteFill style={{backgroundColor: INK, overflow: 'hidden'}}>
    <BlurredVideoBackground />
    <ProgressLine />
    <TopicStrap effects={effects} />
    <DynamicGuideCard openingTitle={openingTitle} effects={effects} />
    <CenterLongformWindow effects={effects} />
    {karaokeCues
      ? <KaraokeSubtitle cues={karaokeCues} hideUntilFrame={openingKaraokeDurationInFrames} />
      : <PhraseSubtitle />}
    <AudioReactiveWaveform />
    <BrandMark />
    {openingThumbnail && openingKaraokeDurationInFrames > 0
      ? <OpeningThumbnailOverlay thumbnail={openingThumbnail} durationInFrames={openingKaraokeDurationInFrames} />
      : karaokeCues && openingKaraokeDurationInFrames > 0
      ? <OpeningKaraokeOverlay cues={karaokeCues} durationInFrames={openingKaraokeDurationInFrames} />
      : null}
  </AbsoluteFill>
);
