/* Homepage mission: the line draws once as it comes into view. */
(function () {
  var d = document;
  if (!window.IntersectionObserver || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.remove('wait'); io.unobserve(x.target); } }); }, { threshold: .25 });
  [].forEach.call(d.querySelectorAll('.mi'), function (x) { if (x.getBoundingClientRect().top > innerHeight) { x.classList.add('wait'); io.observe(x); } });
})();
