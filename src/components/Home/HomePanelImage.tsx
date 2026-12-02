interface Props {
  className: string;
  media: string;
  srcSet: string;
  sizes: string;
  priority: boolean;
}

export default function HomePanelImage({ className, media, srcSet, sizes, priority }: Props) {
  return (
    <picture>
      <source media={media} srcSet={srcSet} sizes={sizes} type="image/webp" />
      <img
        src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw=="
        alt=""
        width={1920}
        height={1080}
        className={className}
        loading={priority ? "eager" : "lazy"}
        fetchPriority={priority ? "high" : undefined}
      />
    </picture>
  );
}
