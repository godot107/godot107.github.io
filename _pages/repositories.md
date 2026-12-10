---
layout: page
permalink: /repositories/
title: repositories
description: What I have been building lately, most recently updated first. # Rules in _data/repositories.yml (repo_cards); refreshed daily by the deploy workflow.
nav: true
nav_order: 4
---

{% comment %}
  Cards are rendered from _data/repo_cards.yml (built by bin/make_repo_cards.py), not
  embedded from github-readme-stats / github-profile-trophy: both public Vercel
  deployments were shut off in Dec 2026 and the page went blank.
{% endcomment %}

{% for user in site.data.repositories.github_users %}
<p>All public code: <a href="https://github.com/{{ user }}" target="_blank" rel="noopener noreferrer">github.com/{{ user }}</a></p>
{% endfor %}

{% if site.data.repo_cards %}

<div class="row row-cols-1 row-cols-md-2 mt-2">
  {% for repo in site.data.repo_cards %}
  <div class="col mb-4">
    <a href="{{ repo.url }}" target="_blank" rel="noopener noreferrer">
      <div class="card h-100 hoverable">
        <div class="card-body">
          <h3 class="card-title" style="font-size: 1.1rem;"><i class="fa-brands fa-github"></i> {{ repo.name }}</h3>
          {% if repo.description != "" %}
          <p class="card-text">{{ repo.description | truncate: 160 }}</p>
          {% endif %}
          <p class="card-text text-muted" style="font-size: 0.85rem;">
            {% if repo.language != "" %}{{ repo.language }} &middot; {% endif %}
            {% if repo.stars > 0 %}<i class="fa-solid fa-star"></i> {{ repo.stars }} &middot; {% endif %}
            updated {{ repo.pushed | date: '%b %Y' }}
          </p>
        </div>
      </div>
    </a>
  </div>
  {% endfor %}
</div>
{% endif %}
