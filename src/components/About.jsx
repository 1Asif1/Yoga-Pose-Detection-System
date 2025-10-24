import React from 'react';
import '../styles/About.css';
import { GithubIcon, LinkedInIcon, TwitterIcon } from './Icons';

function About() {
  const teamMembers = [
    {
      name: "Aakash Singh",
      role: "AI Specialist",
      image: "https://static.vecteezy.com/system/resources/previews/002/002/403/non_2x/man-with-beard-avatar-character-isolated-icon-free-vector.jpg",
      github: "https://github.com/",
      linkedin: "https://linkedin.com/in/",
      twitter: "https://twitter.com/",
      bio: "Full-stack developer with expertise in AI and machine learning."
    },
    {
      name: "Asif Kamal",
      role: "Backend Developer",
      image: "https://static.vecteezy.com/system/resources/previews/014/194/232/non_2x/avatar-icon-human-a-person-s-badge-social-media-profile-symbol-the-symbol-of-a-person-vector.jpg",
      github: "https://github.com/",
      linkedin: "https://linkedin.com/in/",
      twitter: "https://twitter.com/",
      bio: "A great backend developer with knowledge of AI and machine learning."
    },
    {
      name: "Aditya Anjan Jha",
      role: "Frontend Developer",
      image: "https://static.vecteezy.com/system/resources/previews/014/194/218/non_2x/avatar-icon-human-a-person-s-badge-social-media-profile-symbol-the-symbol-of-a-person-vector.jpg",
      github: "https://github.com/",
      linkedin: "https://linkedin.com/in/",
      twitter: "https://twitter.com/",
      bio: "Passionate about creating intuitive and accessible user experiences. Leading the design of our yoga platform."
    },

  ];

  return (
    <div className="about-container">
      <section className="about-hero">
        <h1>About Us</h1>
        <p className="about-mission">
          We're on a mission to make yoga accessible to everyone through 
          technology. Our team combines expertise in AI, development, design, 
          and yoga to create an innovative learning platform.
        </p>
      </section>

      <section className="team-section">
        <h2>Meet Our Team</h2>
        <div className="team-grid">
          {teamMembers.map((member, index) => (
            <div key={index} className="team-card">
              <div className="card-header">
                <img src={member.image} alt={member.name} className="profile-image" />
                <h3>{member.name}</h3>
                <p className="role">{member.role}</p>
              </div>
              <p className="bio">{member.bio}</p>
              <div className="social-links">
                <a href={member.github} target="_blank" rel="noopener noreferrer">
                  <GithubIcon />
                </a>
                <a href={member.linkedin} target="_blank" rel="noopener noreferrer">
                  <LinkedInIcon />
                </a>
                <a href={member.twitter} target="_blank" rel="noopener noreferrer">
                  <TwitterIcon />
                </a>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="values-section">
        <h2>Our Values</h2>
        <div className="values-grid">
          <div className="value-card">
            <h3>Innovation</h3>
            <p>Pushing the boundaries of technology to enhance yoga practice</p>
          </div>
          <div className="value-card">
            <h3>Accessibility</h3>
            <p>Making yoga learning available to everyone, everywhere</p>
          </div>
          <div className="value-card">
            <h3>Quality</h3>
            <p>Ensuring accurate and reliable pose detection and feedback</p>
          </div>
        </div>
      </section>
    </div>
  );
}

export default About; 