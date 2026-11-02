import { api } from '#lib/api/client.ts';
import { choice, JOB_PAGE_SIZE, MIN_SCORES, TOWN_SIZES } from '#lib/jobs.ts';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ fetch, url }) => {
	const filters = {
		onlyNew: url.searchParams.get('neu') === '1',
		excluded: url.searchParams.get('ausgeblendet') === '1',
		sort: url.searchParams.get('sort') === 'datum' ? ('date' as const) : ('score' as const),
		minScore: choice<number>(url.searchParams.get('score'), MIN_SCORES, 0),
		townSize: TOWN_SIZES.find((t) => t.key === url.searchParams.get('einwohner')) ?? null,
		city: url.searchParams.get('stadt'),
		remote: url.searchParams.get('remote') === '1'
	};
	const [health, run, matches] = await Promise.all([
		api.GET('/api/health', { fetch }),
		api.GET('/api/runs/latest', { fetch }),
		api.GET('/api/matches', {
			fetch,
			params: {
				query: {
					only_new: filters.onlyNew,
					excluded: filters.excluded,
					sort: filters.sort,
					min_score: filters.minScore,
					min_population: filters.townSize?.min,
					max_population: filters.townSize?.max,
					city: filters.city ?? undefined,
					remote: filters.remote,
					limit: JOB_PAGE_SIZE
				}
			}
		})
	]);
	return {
		filters,
		health: health.data ?? null,
		run: run.data ?? null,
		matches: matches.data ?? { total: 0, new: 0, excluded: 0, items: [] }
	};
};
