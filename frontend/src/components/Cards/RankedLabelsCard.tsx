import { Card } from "@mantine/core";
import "../../styles/index.css";
import { TrendingKeyword } from "../../types/trendingKeyword";

const uparrow = "/src/assets/vectors/uparrow.svg";
const downarrow = "/src/assets/vectors/downarrow.svg";

type TrendArrowProps = {
  direction: TrendingKeyword["trend"];
};

type KeywordItemProps = TrendingKeyword;

type RankedLabelsCardProps = {
  title?: string;
  subtitle?: string;
  keywords?: TrendingKeyword[];
  loading?: boolean;
};

function TrendArrow({ direction }: TrendArrowProps) {
  if (direction === "up") {
    return <img src={uparrow} alt="Up Arrow" />;
  }
  return <img src={downarrow} alt="Down Arrow" />;
}

function KeywordItem({ rank, keyword, trend }: KeywordItemProps) {
  return (
    <div className="keyword-item">
      <div className="keyword-item__badge">{rank}</div>
      <span className="keyword-item__label">{keyword}</span>
      <TrendArrow direction={trend} />
    </div>
  );
}

export default function RankedLabelsCard({
  title = "Trending Keywords",
  subtitle = "Top 5 keywords from community posts & comments",
  keywords = [],
  loading = false,
}: RankedLabelsCardProps) {
  const leftItems = keywords.filter(
    (_, i) => i % 2 === 0 && i < keywords.length - 1,
  );
  const rightItems = keywords.filter((_, i) => i % 2 === 1);
  const lastItem =
    keywords.length % 2 === 1 ? keywords[keywords.length - 1] : null;

  return (
    <Card
      withBorder
      padding="lg"
      radius="md"
      className="keywords-card"
      shadow="xs"
    >
      <div className="card-header">
        <h2 className="card-title">{title}</h2>
        <p className="card-subtitle">{subtitle}</p>
      </div>

      {loading ? (
        <div className="keywords-card__loading">Loading...</div>
      ) : (
        <div className="keywords-card__grid">
          {leftItems.map((item, i) => (
            <div key={item.rank} className="keywords-card__row">
              <KeywordItem {...item} />
              {rightItems[i] ? <KeywordItem {...rightItems[i]} /> : null}
            </div>
          ))}
          {lastItem ? (
            <div className="keywords-card__row keywords-card__row--last">
              <KeywordItem {...lastItem} />
              <div className="keyword-item__spacer" />
            </div>
          ) : null}
        </div>
      )}
    </Card>
  );
}
