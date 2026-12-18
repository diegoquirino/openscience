package io.github.diegoquirino.veredito.config;

import io.github.diegoquirino.veredito.domain.importing.BlockPlan;
import io.github.diegoquirino.veredito.persistence.BlockRepository;
import io.github.diegoquirino.veredito.persistence.TaskRepository;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Redistributes items with zero classifications into new blocks of the configured size (spec 059).
 */
@Service
public class BlockRecalculateService {

    private final JdbcClient jdbc;
    private final BlockRepository blocks;
    private final TaskRepository tasks;

    public BlockRecalculateService(JdbcClient jdbc, BlockRepository blocks, TaskRepository tasks) {
        this.jdbc = jdbc;
        this.blocks = blocks;
        this.tasks = tasks;
    }

    public record Result(int recalculatedItemCount, int createdBlockCount) {}

    private record ItemRef(long id, long batchId, long blockId, int position, boolean labeled) {}

    @Transactional
    public Result recalculate(int blockSize) {
        List<Long> batchIds = jdbc.sql("""
                        SELECT DISTINCT batch_id FROM item ORDER BY batch_id""")
                .query(Long.class)
                .list();
        if (batchIds.isEmpty()) {
            return new Result(0, 0);
        }

        int moved = 0;
        int created = 0;
        int nextNumber = blocks.maxNumber() + 1;
        int nextQueue = tasks.maxQueuePosition() + 1;

        for (long batchId : batchIds) {
            List<ItemRef> items = listBatchItems(batchId);
            List<ItemRef> movable = items.stream().filter(item -> !item.labeled()).toList();
            if (movable.isEmpty()) {
                continue;
            }

            List<Integer> sizes = BlockPlan.sizes(movable.size(), blockSize);
            int offset = 0;
            for (int size : sizes) {
                long blockId = blocks.insert(batchId, nextNumber++, size);
                tasks.insertFree(blockId, 1, nextQueue++);
                tasks.insertFree(blockId, 2, nextQueue++);
                created++;
                for (int position = 1; position <= size; position++) {
                    ItemRef item = movable.get(offset++);
                    jdbc.sql("UPDATE item SET block_id = ?, position = ? WHERE id = ?")
                            .params(blockId, position, item.id())
                            .update();
                    moved++;
                }
            }

            Map<Long, List<ItemRef>> remainingByBlock = new LinkedHashMap<>();
            for (ItemRef item : listBatchItems(batchId)) {
                remainingByBlock.computeIfAbsent(item.blockId(), key -> new ArrayList<>()).add(item);
            }

            for (Map.Entry<Long, List<ItemRef>> entry : remainingByBlock.entrySet()) {
                List<ItemRef> labeled = entry.getValue().stream().filter(ItemRef::labeled).toList();
                if (labeled.isEmpty()) {
                    // New blocks (all unlabeled) already have correct positions; empty old blocks are deleted below.
                    continue;
                }
                compactBlock(entry.getKey(), labeled);
            }

            deleteEmptyBlocks(batchId);
        }

        return new Result(moved, created);
    }

    private List<ItemRef> listBatchItems(long batchId) {
        return jdbc.sql("""
                        SELECT i.id, i.batch_id, i.block_id, i.position,
                               EXISTS(SELECT 1 FROM response r WHERE r.item_id = i.id) AS labeled
                        FROM item i
                        INNER JOIN block b ON b.id = i.block_id
                        WHERE i.batch_id = ?
                        ORDER BY b.number, i.position, i.id""")
                .param(batchId)
                .query((rs, row) -> new ItemRef(
                        rs.getLong("id"),
                        rs.getLong("batch_id"),
                        rs.getLong("block_id"),
                        rs.getInt("position"),
                        rs.getBoolean("labeled")))
                .list();
    }

    private void compactBlock(long blockId, List<ItemRef> frozen) {
        if (frozen.isEmpty()) {
            return;
        }
        // Two-phase positions avoid unique (block_id, position) clashes while compacting.
        // Offset stays within TINYINT (max block size 30 → at most 70).
        for (ItemRef item : frozen) {
            jdbc.sql("UPDATE item SET position = ? WHERE id = ?")
                    .params(item.position() + 40, item.id())
                    .update();
        }
        int position = 1;
        for (ItemRef item : frozen) {
            jdbc.sql("UPDATE item SET position = ? WHERE id = ?")
                    .params(position++, item.id())
                    .update();
        }
        jdbc.sql("UPDATE block SET size = ? WHERE id = ?")
                .params(frozen.size(), blockId)
                .update();
    }

    private void deleteEmptyBlocks(long batchId) {
        List<Long> empty = jdbc.sql("""
                        SELECT b.id FROM block b
                        WHERE b.batch_id = ?
                          AND NOT EXISTS (SELECT 1 FROM item i WHERE i.block_id = b.id)""")
                .param(batchId)
                .query(Long.class)
                .list();
        for (long blockId : empty) {
            jdbc.sql("DELETE FROM task WHERE block_id = ?").param(blockId).update();
            jdbc.sql("DELETE FROM block WHERE id = ?").param(blockId).update();
        }
    }
}
