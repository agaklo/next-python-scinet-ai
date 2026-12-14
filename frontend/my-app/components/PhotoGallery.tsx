"use client";

import Image from "next/image";
import { useRef, useState } from "react";
import type { Photo } from "@/models/article";

type PhotoGalleryProps = {
  photos: Photo[];
};

export default function PhotoGallery({ photos }: PhotoGalleryProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [selected, setSelected] = useState<Photo | null>(null);

  function open(photo: Photo) {
    setSelected(photo);
    dialogRef.current?.showModal();
  }

  function close() {
    dialogRef.current?.close();
  }

  return (
    <>
      {photos.map((photo) => (
        <button
          key={photo.src}
          type="button"
          aria-label="Powiększ zdjęcie"
          onClick={() => open(photo)}
          className="cursor-zoom-in overflow-hidden rounded-2xl border border-black/[.08] dark:border-white/[.145]"
        >
          <Image
            src={photo.src}
            alt={photo.alt}
            width={photo.width}
            height={photo.height}
            sizes="(min-width: 768px) 640px, 100vw"
            className="h-auto w-full"
            preload
          />
        </button>
      ))}
      <dialog
        ref={dialogRef}
        onClick={(event) => {
          if (event.target === event.currentTarget) {
            close();
          }
        }}
        className="m-auto max-w-[90vw] rounded-2xl bg-white p-4 backdrop:bg-black/80 dark:bg-black"
      >
        {selected && (
          <Image
            src={selected.src}
            alt={selected.alt}
            width={selected.width}
            height={selected.height}
            sizes="90vw"
            className="h-auto max-h-[80vh] w-auto"
          />
        )}
        <button
          type="button"
          onClick={close}
          className="mt-4 flex h-10 w-full items-center justify-center rounded-full bg-foreground px-5 text-sm font-medium text-background transition-colors hover:bg-[#383838] dark:hover:bg-[#ccc]"
        >
          Zamknij
        </button>
      </dialog>
    </>
  );
}
