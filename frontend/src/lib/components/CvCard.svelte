<script lang="ts">
	import { invalidateAll } from '$app/navigation';
	import { api, errorMessage, uploadDocument, type Schemas } from '#lib/api/client.ts';
	import Icon from '#lib/components/Icon.svelte';
	import { formatBytes, formatDateTime } from '#lib/labels.ts';

	let { cv }: { cv: Schemas['DocumentOut'] | null } = $props();

	let uploading = $state(false);
	let error = $state<string | null>(null);

	const extracting = $derived(cv?.extraction_status === 'running');

	async function upload(input: HTMLInputElement) {
		const file = input.files?.[0];
		if (!file) return;
		uploading = true;
		error = null;
		const result = await uploadDocument('cv', file);
		if (result.error) error = `${file.name}: ${result.error}`;
		input.value = '';
		uploading = false;
		await invalidateAll();
	}

	async function extract(doc: Schemas['DocumentOut']) {
		error = null;
		const response = await api.POST('/api/documents/{document_id}/extract', {
			params: { path: { document_id: doc.id } }
		});
		if (response.error) error = errorMessage(response.error);
		await invalidateAll();
	}
</script>

<section class="card cv">
	<Icon name={extracting ? 'loader' : 'file-text'} class={extracting ? 'spin' : ''} />
	<div class="info">
		{#if cv}
			<div class="row">
				<!-- API file download, not an app route -->
				<!-- eslint-disable-next-line svelte/no-navigation-without-resolve -->
				<a href="/api/documents/{cv.id}/file" target="_blank" rel="noopener">{cv.filename}</a>
				<span class="muted small"
					>{formatBytes(cv.size_bytes)} · hochgeladen {formatDateTime(cv.uploaded_at)}</span
				>
			</div>
			<p class="small">
				{#if !cv.has_text}
					<span class="warn"
						>Kein Text gefunden – vermutlich ein gescanntes PDF. Bitte ein Text-PDF hochladen.</span
					>
				{:else if extracting}
					Wird ausgelesen … Die Angaben werden danach automatisch eingetragen (dauert bis zu einer
					Minute).
				{:else if cv.extraction_status === 'done'}
					<span class="ok">✓ Ausgelesen</span>
					{#if cv.extracted_at}<span class="muted">{formatDateTime(cv.extracted_at)}</span>{/if}
					<button type="button" class="link" onclick={() => extract(cv)}>Erneut auslesen</button>
				{:else if cv.extraction_status === 'failed'}
					<span class="error">Auslesen fehlgeschlagen: {cv.extraction_error}</span>
					<button type="button" class="link" onclick={() => extract(cv)}>Erneut versuchen</button>
				{:else}
					<button type="button" class="link" onclick={() => extract(cv)}>Auslesen</button>
				{/if}
			</p>
		{:else}
			<p class="small">
				Noch kein Lebenslauf. Lade ein Text-PDF hoch, dann wird das Profil automatisch ausgefüllt.
			</p>
		{/if}
		{#if error}<p class="small error" role="alert">{error}</p>{/if}
	</div>
	<label class="upload" class:disabled={uploading || extracting}>
		<input
			type="file"
			accept=".pdf,application/pdf"
			disabled={uploading || extracting}
			onchange={(e) => upload(e.currentTarget)}
		/>
		<span
			><Icon name={uploading ? 'loader' : 'upload'} size={16} class={uploading ? 'spin' : ''} />
			{uploading ? 'Lädt hoch …' : cv ? 'Neuen Lebenslauf hochladen' : 'Lebenslauf hochladen'}</span
		>
	</label>
</section>

<style>
	.cv {
		display: flex;
		align-items: center;
		gap: 0.75rem;
		flex-wrap: wrap;
	}
	.info {
		flex: 1 1 18rem;
		min-width: 0;
	}
	.row {
		display: flex;
		align-items: baseline;
		gap: 0.6rem;
		flex-wrap: wrap;
	}
	.small {
		font-size: 0.85rem;
		margin: 0.2rem 0 0;
	}
	.link {
		background: none;
		border: none;
		padding: 0;
		color: var(--accent);
		cursor: pointer;
		font: inherit;
	}
	.upload input {
		position: absolute;
		opacity: 0;
		width: 1px;
		height: 1px;
	}
	.upload span {
		display: inline-flex;
		align-items: center;
		gap: 0.35rem;
		background: var(--accent);
		color: var(--accent-text);
		border-radius: 6px;
		padding: 0.35rem 0.8rem;
		cursor: pointer;
	}
	.upload.disabled span {
		opacity: 0.6;
		cursor: default;
	}
	.upload:focus-within span {
		outline: 2px solid var(--accent);
		outline-offset: 2px;
	}
</style>
