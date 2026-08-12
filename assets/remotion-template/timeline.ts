export type GuideItem = {
  start: number;
  end: number;
  title: string;
  description: string;
};

export type CaptionItem = {
  start: number;
  end: number;
  text: string;
  accent: string;
};

// Replace these neutral examples with complete, gap-free ranges for the new clip.
export const guides: GuideItem[] = [
  {start: 0, end: 5, title: '문제의 출발점', description: '시청자가 처음 마주한 상황'},
  {start: 5, end: 10, title: '핵심 원인 발견', description: '표면적인 말 뒤의 이유'},
  {start: 10, end: 15, title: '실행 방법 제시', description: '영상에서 실제로 보여주는 단계'},
  {start: 15, end: 20, title: '결과를 정리한다', description: '과장 없이 실무 가치로 마무리'},
];

export const captions: CaptionItem[] = [
  {start: 0, end: 5, text: '첫 번째 핵심 문장을 입력하세요', accent: '핵심 문장'},
  {start: 5, end: 10, text: '두 번째 발화 자막을 입력하세요', accent: '발화 자막'},
  {start: 10, end: 15, text: '방법을 보여주는 문장을 입력하세요', accent: '방법'},
  {start: 15, end: 20, text: '마지막 결론을 입력하세요', accent: '결론'},
];

