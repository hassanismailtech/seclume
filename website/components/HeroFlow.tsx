"use client";

import { useId, useState } from "react";
import { ArrowRight, ArrowLeft, Pause, Play } from "lucide-react";
import { BRAND_NAME, PRODUCT_NAME } from "@/lib/brand.mjs";
import { Button } from "./ui/button";
import { BrandMark } from "./BrandMark";
import { FLOW_ENTITIES, FLOW_REQUEST, FLOW_MODEL_REQUEST, FLOW_MODEL_REPLY, FLOW_APP_REPLY, flowFragments } from "./HeroFlow-data.mjs";
import "./HeroFlow.css";

function Fragments({ text }: { text: string }) {
  return flowFragments(text).map((part, index) => part.type
    ? <span key={index} className="entity-chip" data-entity={part.type}>{part.text.startsWith("[[") ? <code>{part.text}</code> : part.text}</span>
    : part.text);
}

export function HeroFlow({ compact = false }: { compact?: boolean }) {
  const id = useId();
  const [playing, setPlaying] = useState(true);
  return (
    <figure className={`hero-flow${compact ? " hero-flow--compact" : ""}`} data-playing={playing} data-ui aria-labelledby={`${id}-caption`}>
      <figcaption id={`${id}-caption`} className="flow-heading">
        <span><strong>{PRODUCT_NAME}</strong><span className="flow-subtitle">Synthetic illustration</span></span>
        <Button variant="outline" size="sm" type="button" className="flow-control" aria-label={`${playing ? "Pause" : "Play"} simulation`} aria-controls={id} onClick={() => setPlaying(value => !value)}>
          {playing ? <Pause aria-hidden="true" size={16} /> : <Play aria-hidden="true" size={16} />}{playing ? "Pause" : "Play"}<span className="sr-only"> simulation</span>
        </Button>
      </figcaption>
      <div id={id} className="flow-grid" aria-hidden="true">
        <section className="flow-panel" data-flow-panel="app">
          <h3>Your app</h3><p className="flow-caption">Inside your boundary</p>
          <div className="flow-message">
            <p className="flow-request"><Fragments text={FLOW_REQUEST} /></p>
            <div className="flow-return"><span className="flow-caption">Restored reply</span><p><Fragments text={FLOW_APP_REPLY} /></p></div>
          </div>
        </section>
        <div className="flow-link"><ArrowRight className="flow-forward" /><ArrowLeft className="flow-back" /></div>
        <section className="flow-panel flow-boundary" data-flow-panel="proxy">
          <h3><BrandMark className="size-5" />{BRAND_NAME}</h3><p className="flow-caption">Scrubber / Session Map</p>
          <div className="flow-swaps">{FLOW_ENTITIES.map(entity => <div key={entity.type} className="flow-swap" data-entity={entity.type}>
            <span className="entity-chip flow-original">{entity.original}</span><code className="entity-chip flow-placeholder">{entity.placeholder}</code>
          </div>)}</div>
          <p className="flow-local">Temporary Session Map</p>
        </section>
        <div className="flow-link"><ArrowRight className="flow-forward" /><ArrowLeft className="flow-back" /></div>
        <section className="flow-panel" data-flow-panel="model">
          <h3>Upstream</h3><p className="flow-caption">Wire Tap / post-scrub only</p>
          <p className="flow-model-request"><Fragments text={FLOW_MODEL_REQUEST} /></p>
          <div className="flow-model-reply"><span className="flow-caption">Simulated model reply</span><p><Fragments text={FLOW_MODEL_REPLY} /></p></div>
        </section>
      </div>
      <p className="flow-description">The private Proxy replaces detected identifiers with Placeholders for Upstream and restores known values on return. Fixed synthetic illustration; no model call.</p>
    </figure>
  );
}
