let slideIndex = 0;

function moveSlide(step) {
  const slides = document.querySelectorAll('.image-slide');
  slideIndex = (slideIndex + step + slides.length) % slides.length;
  updateSlidePosition();
}

function updateSlidePosition() {
  const slides = document.querySelectorAll('.image-slide');
  const slideWidth = slides[0].offsetWidth;
  document.querySelector('.gallery-container').style.transform = `translateX(-${slideIndex * slideWidth}px)`;
}
