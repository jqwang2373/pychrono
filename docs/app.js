const reelVideo = document.querySelector("#reelVideo");
const reelVideoSource = document.querySelector("#reelVideoSource");
const reelImage = document.querySelector("#reelImage");
const reelTrack = document.querySelector("#reelTrack");
const reelTitle = document.querySelector("#reelTitle");
const reelCopy = document.querySelector("#reelCopy");
const reelItems = Array.from(document.querySelectorAll(".reel-item"));

function setPillClass(name) {
  reelTrack.className = `pill ${name || "blue"}`;
}

function selectReelItem(button) {
  const kind = button.dataset.kind;
  const src = button.dataset.src;
  const poster = button.dataset.poster || "";

  reelItems.forEach((item) => item.classList.toggle("is-active", item === button));

  if (kind === "video") {
    reelImage.classList.add("is-hidden");
    reelVideo.classList.remove("is-hidden");
    reelVideo.pause();
    reelVideoSource.src = src;
    reelVideo.poster = poster;
    reelVideo.load();
  } else {
    reelVideo.pause();
    reelVideo.classList.add("is-hidden");
    reelImage.classList.remove("is-hidden");
    reelImage.src = src;
    reelImage.alt = button.dataset.title || "Selected artifact preview";
  }

  reelTrack.textContent = button.dataset.track || "Artifact";
  setPillClass(button.dataset.pill);
  reelTitle.textContent = button.dataset.title || "";
  reelCopy.textContent = button.dataset.copy || "";
}

reelItems.forEach((button) => {
  button.addEventListener("click", () => selectReelItem(button));
});
