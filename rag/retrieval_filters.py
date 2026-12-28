def filter_relevant_chunks(results, distance_threshold):
    filtered_chunks = []
    for chunk in results:
        if chunk.get("distance")>distance_threshold:
            continue

        filtered_chunks.append(chunk)

    return filtered_chunks