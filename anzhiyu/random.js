var posts=["spark-ctf/week4/","spark-ctf/week1/","spark-ctf/week3/","spark-ctf/week2/"];function toRandomPost(){
    pjax.loadUrl('/'+posts[Math.floor(Math.random() * posts.length)]);
  };